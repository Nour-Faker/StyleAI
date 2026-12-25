// French names for the values used by the API

const LABELS = {
  // Categories
  't-shirt': 'T-shirt', 'tank top': 'Débardeur', 'dress shirt': 'Chemise', blouse: 'Blouse',
  sweater: 'Pull', hoodie: 'Sweat à capuche', jacket: 'Veste', coat: 'Manteau', blazer: 'Blazer',
  vest: 'Gilet', jeans: 'Jean', trousers: 'Pantalon', shorts: 'Short', skirt: 'Jupe',
  leggings: 'Legging', joggers: 'Jogging', sneakers: 'Baskets', boots: 'Bottines',
  loafers: 'Mocassins', heels: 'Talons', sandals: 'Sandales', flats: 'Ballerines', dress: 'Robe',
  jumpsuit: 'Combinaison', suit: 'Costume', scarf: 'Écharpe', hat: 'Chapeau', belt: 'Ceinture',
  bag: 'Sac', sunglasses: 'Lunettes de soleil', watch: 'Montre', jewelry: 'Bijou',
  // Colors
  white: 'blanc', ivory: 'ivoire', cream: 'crème', beige: 'beige', silver: 'gris clair',
  gray: 'gris', charcoal: 'anthracite', black: 'noir', navy: 'bleu marine', blue: 'bleu',
  'sky blue': 'bleu ciel', teal: 'bleu canard', green: 'vert', olive: 'olive', sage: 'vert sauge',
  lime: 'citron vert', 'light yellow': 'jaune pâle', yellow: 'jaune', mustard: 'moutarde',
  orange: 'orange', rust: 'rouille', coral: 'corail', red: 'rouge', burgundy: 'bordeaux',
  pink: 'rose', 'hot pink': 'fuchsia', purple: 'violet', lavender: 'lavande', tan: 'sable',
  camel: 'camel', brown: 'marron',
  // Styles
  casual: 'décontracté', formal: 'habillé', 'smart casual': 'chic décontracté',
  streetwear: 'streetwear', athleisure: 'athleisure', minimalist: 'minimaliste',
  bohemian: 'bohème', preppy: 'preppy', vintage: 'vintage', elegant: 'élégant',
  sporty: 'sportif', business: 'bureau', romantic: 'romantique', edgy: 'audacieux',
  // Weather, written to follow "10° et"
  sunny: 'ensoleillé', 'mostly sunny': 'plutôt ensoleillé', 'partly cloudy': 'quelques nuages',
  cloudy: 'nuageux', foggy: 'du brouillard', drizzle: 'de la bruine', 'light rain': 'une pluie fine',
  rain: 'de la pluie', 'heavy rain': 'une forte pluie', 'light snow': 'un peu de neige',
  snow: 'de la neige', 'heavy snow': 'une forte neige', showers: 'des averses',
  'heavy showers': 'de fortes averses', thunderstorm: 'de l’orage',
};

export const label = (value) => LABELS[value] ?? value;

export const describe = (item) =>
  item.colors.length ? `${label(item.category)}, ${label(item.colors[0].name)}` : label(item.category);

export const OCCASIONS = [
  ['casual', 'Tous les jours'],
  ['work', 'Travail'],
  ['date', 'Sortie'],
  ['formal', 'Cérémonie'],
  ['sport', 'Sport'],
];
export const occasionLabel = (value) => OCCASIONS.find(([key]) => key === value)?.[1] ?? value;
