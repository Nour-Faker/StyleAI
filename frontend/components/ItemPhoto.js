import { imageUrl } from '@/lib/api';
import { describe } from '@/lib/labels';

// Photos come from the user's own API, so next/image optimization is not needed
export default function ItemPhoto({ item, className = '', decorative = false }) {
  return (
    // eslint-disable-next-line @next/next/no-img-element
    <img
      src={imageUrl(item)}
      alt={decorative ? '' : describe(item)}
      loading="lazy"
      className={`bg-card object-cover ${className}`}
    />
  );
}
