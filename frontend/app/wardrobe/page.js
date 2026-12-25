'use client';
import { useEffect, useState } from 'react';
import ItemEditor from '@/components/ItemEditor';
import ItemPhoto from '@/components/ItemPhoto';
import { getOptions, getWardrobe, uploadItem } from '@/lib/api';
import { describe, label } from '@/lib/labels';

const UNSURE_BELOW = 0.5;

export default function WardrobePage() {
  const [items, setItems] = useState(null);
  const [options, setOptions] = useState(null);
  const [error, setError] = useState('');
  const [progress, setProgress] = useState(null); // { done, total } while uploading
  const [results, setResults] = useState([]);
  const [editing, setEditing] = useState(null);

  useEffect(() => {
    Promise.all([getWardrobe(), getOptions()]).then(
      ([wardrobe, choices]) => {
        setItems(wardrobe);
        setOptions(choices);
      },
      (e) => setError(e.message),
    );
  }, []);

  const upload = async (event) => {
    const input = event.currentTarget;
    const files = [...input.files];
    setResults([]);
    for (const [index, file] of files.entries()) {
      setProgress({ done: index + 1, total: files.length });
      try {
        const { item, confidence } = await uploadItem(file);
        setItems((current) => [item, ...current]);
        const text = `Ajouté : ${describe(item)}.`;
        setResults((r) => [...r, { text: confidence < UNSURE_BELOW ? `${text} Je ne suis pas sûr du type : vérifie-le.` : text }]);
      } catch (e) {
        setResults((r) => [...r, { text: `${file.name} : ${e.message}`, failed: true }]);
      }
    }
    setProgress(null);
    input.value = ''; // so the same photo can be chosen again
  };

  if (error) return <p role="alert" className="text-lg">{error}</p>;

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="title text-4xl sm:text-5xl">Garde-robe</h1>
          <p className="mt-2 text-soft">
            {items?.length ? `${items.length} vêtement${items.length > 1 ? 's' : ''}. Choisis-en un pour le corriger.` : 'Une photo par vêtement, sur fond uni si possible.'}
          </p>
        </div>
        <label className={`btn btn-primary has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-pine ${progress ? 'pointer-events-none opacity-60' : 'cursor-pointer'}`}>
          <input type="file" multiple accept="image/jpeg,image/png,image/webp" onChange={upload} disabled={!items || Boolean(progress)} className="sr-only" />
          {progress ? `Analyse ${progress.done} sur ${progress.total}…` : 'Ajouter des photos'}
        </label>
      </div>

      <ul aria-live="polite" className="mt-4 grid gap-1">
        {results.map((result, i) => (
          <li key={i} className={result.failed ? 'text-alert' : 'text-pine'}>{result.text}</li>
        ))}
      </ul>

      {items === null ? (
        <p className="py-16 text-soft">Chargement…</p>
      ) : items.length === 0 ? (
        <div className="mt-8 max-w-xl rounded-lg border border-dashed border-soft p-8">
          <p className="title text-xl">Ta garde-robe est vide</p>
          <p className="mt-2 text-soft">
            Ajoute au moins un haut, un bas et des chaussures : c’est ce qu’il faut pour une première tenue.
          </p>
        </div>
      ) : (
        <ul className="mt-6 grid grid-cols-2 gap-x-3 gap-y-6 sm:grid-cols-3 sm:gap-x-4 lg:grid-cols-4">
          {items.map((item) => (
            <li key={item.id}>
              <button type="button" onClick={() => setEditing(item)} className="group block w-full text-left">
                <ItemPhoto item={item} decorative className="aspect-square w-full rounded-lg group-hover:ring-2 group-hover:ring-ink" />
                <span className="mt-2 block font-medium">{describe(item)}</span>
                <span className="block text-sm text-soft">{item.style_tags.map(label).join(', ')}</span>
              </button>
            </li>
          ))}
        </ul>
      )}

      {editing && (
        <ItemEditor
          item={editing}
          options={options}
          onClose={() => setEditing(null)}
          onSaved={(saved) => {
            setItems((current) => current.map((i) => (i.id === saved.id ? saved : i)));
            setEditing(null);
          }}
          onDeleted={(deleted) => {
            setItems((current) => current.filter((i) => i.id !== deleted.id));
            setEditing(null);
          }}
        />
      )}
    </>
  );
}
