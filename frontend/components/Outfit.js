import { describe } from '@/lib/labels';
import ItemPhoto from './ItemPhoto';

export default function Outfit({ outfit, busy, onFeedback }) {
  const worn = outfit.feedback === 'worn_today';
  const liked = outfit.feedback === 'like';
  return (
    <section aria-label="Tenue du jour" className="grid gap-8 lg:grid-cols-[3fr_2fr] lg:gap-12">
      <ul className="grid grid-cols-2 gap-3 sm:gap-4">
        {outfit.items.map((item) => (
          <li key={item.id}>
            <ItemPhoto item={item} decorative className="aspect-square w-full rounded-lg" />
            <p className="mt-2 text-sm sm:text-base">{describe(item)}</p>
          </li>
        ))}
      </ul>

      <div className="lg:sticky lg:top-8 lg:self-start">
        <h2 className="title text-2xl">Pourquoi cette tenue</h2>
        <p className="mt-3 max-w-prose text-lg leading-relaxed">
          {outfit.explanation ?? (
            <span className="text-soft">
              La tenue est prête, mais le styliste n’a pas pu l’expliquer. Vérifie qu’Ollama est lancé, puis recharge la page.
            </span>
          )}
        </p>
        <div className="mt-6 flex flex-wrap gap-2">
          <button className="btn btn-primary" disabled={busy || worn} onClick={() => onFeedback('worn_today')}>
            {worn ? 'Portée aujourd’hui' : 'Je la porte'}
          </button>
          {!worn && (
            <>
              <button className="btn" disabled={busy || liked} onClick={() => onFeedback('like')}>
                {liked ? 'Enregistrée' : 'J’aime'}
              </button>
              <button className="btn" disabled={busy} onClick={() => onFeedback('skip')}>
                Une autre
              </button>
            </>
          )}
        </div>
      </div>
    </section>
  );
}
