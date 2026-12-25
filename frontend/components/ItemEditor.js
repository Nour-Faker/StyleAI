'use client';
import { useEffect, useRef, useState } from 'react';
import { deleteItem, updateItem } from '@/lib/api';
import { describe, label } from '@/lib/labels';
import ItemPhoto from './ItemPhoto';

export default function ItemEditor({ item, options, onSaved, onDeleted, onClose }) {
  const dialog = useRef(null);
  const [busy, setBusy] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    dialog.current.showModal();
  }, []);

  const run = async (action) => {
    setBusy(true);
    setError('');
    try {
      await action();
    } catch (e) {
      setError(e.message);
      setBusy(false);
    }
  };

  const save = (event) => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const color = form.get('color');
    const changes = {
      category: form.get('category'),
      style_tags: form.getAll('style_tags'),
      brand: form.get('brand').trim() || null,
      notes: form.get('notes').trim() || null,
    };
    // Sending the color replaces all detected colors, so only do it when it changed
    if (color !== item.colors[0]?.name) changes.color = color;
    run(async () => onSaved(await updateItem(item.id, changes)));
  };

  return (
    <dialog
      ref={dialog}
      onClose={onClose}
      aria-labelledby="editor-title"
      className="m-auto max-h-[calc(100dvh-2rem)] w-[calc(100%-2rem)] max-w-3xl overflow-y-auto rounded-lg bg-paper p-5 text-ink backdrop:bg-ink/50 sm:p-7"
    >
      <form onSubmit={save} className="grid gap-6 sm:grid-cols-[2fr_3fr]">
        <div>
          <ItemPhoto item={item} className="aspect-square w-full rounded-lg max-sm:max-w-48" />
          <p className="mt-3 text-sm text-soft">
            {item.times_worn ? `Porté ${item.times_worn} fois` : 'Jamais porté'}
          </p>
        </div>

        <div className="grid gap-4">
          <h2 id="editor-title" className="title text-2xl">{describe(item)}</h2>
          <div className="grid grid-cols-2 gap-3">
            <label className="grid gap-1 text-sm font-medium">
              Type
              <select name="category" defaultValue={item.category} className="field text-base font-normal">
                {options.categories.map((value) => <option key={value} value={value}>{label(value)}</option>)}
              </select>
            </label>
            <label className="grid gap-1 text-sm font-medium">
              Couleur principale
              <select name="color" defaultValue={item.colors[0]?.name} className="field text-base font-normal first-letter:uppercase">
                {options.colors.map(({ name }) => <option key={name} value={name}>{label(name)}</option>)}
              </select>
            </label>
          </div>
          <fieldset>
            <legend className="mb-1 text-sm font-medium">Styles</legend>
            <div className="flex flex-wrap gap-x-4">
              {options.style_tags.map((tag) => (
                <label key={tag} className="flex min-h-9 items-center gap-1.5 text-sm">
                  <input type="checkbox" name="style_tags" value={tag} defaultChecked={item.style_tags.includes(tag)} className="size-4 accent-pine" />
                  {label(tag)}
                </label>
              ))}
            </div>
          </fieldset>
          <label className="grid gap-1 text-sm font-medium">
            Marque
            <input name="brand" defaultValue={item.brand ?? ''} maxLength={100} className="field text-base font-normal" />
          </label>
          <label className="grid gap-1 text-sm font-medium">
            Notes
            <textarea name="notes" defaultValue={item.notes ?? ''} maxLength={500} rows={2} className="field py-2 text-base font-normal" />
          </label>

          {error && <p role="alert" className="text-sm text-alert">{error}</p>}
          <div className="flex flex-wrap gap-2">
            <button className="btn btn-primary" disabled={busy}>Enregistrer</button>
            <button type="button" className="btn" onClick={() => dialog.current.close()}>Annuler</button>
            <button
              type="button"
              disabled={busy}
              className="btn text-alert sm:ml-auto"
              onClick={() => (confirming ? run(async () => { await deleteItem(item.id); onDeleted(item); }) : setConfirming(true))}
            >
              {confirming ? 'Confirmer la suppression' : 'Supprimer'}
            </button>
          </div>
        </div>
      </form>
    </dialog>
  );
}
