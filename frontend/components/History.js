import { occasionLabel } from '@/lib/labels';
import ItemPhoto from './ItemPhoto';

const formatDate = (value) =>
  new Date(value).toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long' });

export default function History({ outfits }) {
  if (!outfits.length) return null;
  return (
    <section className="mt-16 border-t border-line pt-8">
      <h2 className="title text-2xl">Tenues aimées et portées</h2>
      <ul className="mt-5 grid gap-x-6 gap-y-8 sm:grid-cols-2 lg:grid-cols-3">
        {outfits.map((outfit) => (
          <li key={outfit.id}>
            <div className="flex gap-1.5">
              {outfit.items.map((item) => (
                <ItemPhoto key={item.id} item={item} className="aspect-square w-0 max-w-24 flex-1 rounded" />
              ))}
            </div>
            <p className="mt-2 text-sm">
              <span className="first-letter:uppercase">{formatDate(outfit.created_at)}</span>
              <span className="text-soft">
                , {occasionLabel(outfit.occasion).toLowerCase()}, {outfit.feedback === 'worn_today' ? 'portée' : 'aimée'}
              </span>
            </p>
          </li>
        ))}
      </ul>
    </section>
  );
}
