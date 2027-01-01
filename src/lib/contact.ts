import { z } from 'zod';

/** Who the order is for. It is checked and then forgotten: this is a demo, so there is no reason to keep it. */

const text = (empty: string, max: number) =>
  z.string({ error: empty }).trim().min(1, empty).max(max, `Use ${max} characters or fewer.`);

const email = 'Enter your email.';
const postal = 'Enter the four numbers of your postal code.';

export const contactSchema = z.object({
  email: z
    .string({ error: email })
    .trim()
    .min(1, email)
    .max(254, 'Use 254 characters or fewer.')
    .regex(/^[^\s@]+@[^\s@]+\.[^\s@]+$/, 'This email looks incomplete. It should be like name@example.com.'),
  name: text('Enter your name.', 120),
  address: text('Enter your address.', 300),
  city: text('Enter your city.', 120),
  postal: z.string({ error: postal }).trim().regex(/^\d{4}$/, postal),
});

export type Contact = z.input<typeof contactSchema>;
export type ContactField = keyof Contact;

/** What is wrong with one field, or nothing when it is fine. */
export function contactError(field: ContactField, value: string): string | undefined {
  const result = contactSchema.shape[field].safeParse(value);
  return result.success ? undefined : result.error.issues[0].message;
}
