import { defineCollection, z } from 'astro:content';

const documents = defineCollection({
  type: 'content',
  schema: z.object({
    // Bilingual titles
    title_en: z.string(),
    title_bn: z.string(),

    // Metadata
    date: z.string(), // ISO date string: "2024-11-15"
    sector: z.string(), // e.g. "Healthcare", "স্বাস্থ্য"
    sector_en: z.string(),
    sector_bn: z.string(),
    district: z.string(),
    district_en: z.string(),
    district_bn: z.string(),

    // Editorial status
    verification_status: z.enum(['verified', 'pending', 'unverified']),

    // Bilingual summaries
    summary_en: z.string(),
    summary_bn: z.string(),

    // Integrity
    sha256: z.string().length(64), // SHA-256 hex string is always 64 chars
    pdf_path: z.string(), // relative to /public/docs/, e.g. "2024-11-example-01.pdf"

    // Optional: redaction note
    redaction_note_en: z.string().optional(),
    redaction_note_bn: z.string().optional(),
  }),
});

export const collections = { documents };

