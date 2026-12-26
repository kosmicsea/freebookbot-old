import raw from '../../../data/books.json';

export interface Book {
  uid: string; source: string; source_id: string;
  title: string; author: string | null; url: string;
  download_url: string | null; formats: string[];
  cover_url: string | null; description: string;
  subjects: string[]; language: string; pages: number | null;
  published_year: number | null; score: number; tier: string;
  tags: string[]; first_seen: string; last_seen: string;
  slug: string; active: boolean;
}

export const books: Book[] = raw as Book[];

export const allTags = [...new Set(books.flatMap(b => b.tags))].sort();

export const isFresh = (b: Book, days = 7) => {
  const t = Date.parse(b.first_seen + 'T00:00:00Z');
  return (Date.now() - t) / 86400000 <= days;
};
