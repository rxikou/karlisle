'use client';

import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useEffect, useRef, useState, useTransition, type FormEvent, type HTMLAttributes } from 'react';
import { payAction } from '@/app/actions/checkout';
import { GiftBox } from '@/components/GiftBox';
import { Summary } from '@/components/Summary';
import { getProduct } from '@/data/products';
import { contactError, type Contact, type ContactField } from '@/lib/contact';
import { formatPrice } from '@/lib/money';
import type { Outcome } from '@/lib/order';
import { useHydrated } from '@/lib/useHydrated';
import { bagTotal, useBag, type BagLine } from '@/store/bagStore';
import { useUi } from '@/store/uiStore';
import styles from './Checkout.module.css';

const FIELDS: ContactField[] = ['email', 'name', 'address', 'city', 'postal'];
const BLANK: Contact = { email: '', name: '', address: '', city: '', postal: '' };
const SAMPLE: Contact = {
  email: 'maria@example.com',
  name: 'Maria Santos',
  address: '12 Sampaguita Street, San Roque',
  city: 'Marikina',
  postal: '1801',
};
const DECLINED = 'The payment was declined. Nothing was charged, and your bag is still here.';
const FAILED = 'We could not reach the shop. Check your connection and try again. Your order will not be placed twice.';

export function Checkout() {
  const ready = useHydrated();
  const bag = useBag();
  const router = useRouter();
  const [contact, setContact] = useState(BLANK);
  const [errors, setErrors] = useState<Partial<Record<ContactField, string>>>({});
  const [problem, setProblem] = useState('');
  const [busy, startPaying] = useTransition();
  // The bag is emptied as soon as the order is paid. This keeps the page as it was until the next one opens
  const [paid, setPaid] = useState<{ lines: BagLine[]; gift: boolean }>();
  const form = useRef<HTMLFormElement>(null);
  const pay = useRef<HTMLButtonElement>(null);
  const details = useRef<HTMLDetailsElement>(null);
  const attempt = useRef({ key: '', what: '' });

  const { lines, gift } = paid ?? bag;
  const total = bagTotal(lines, gift);

  useEffect(() => {
    if (details.current && matchMedia('(max-width: 900px)').matches) details.current.open = false;
  }, [ready]);

  useEffect(() => {
    if (problem && !busy) pay.current?.focus();
  }, [problem, busy]);

  function check(field: ContactField, value: string) {
    setErrors((current) => ({ ...current, [field]: contactError(field, value) }));
  }

  function fillIn() {
    setContact(SAMPLE);
    setErrors({});
    useUi.getState().say('Sample details filled in');
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy || paid) return;
    const found = Object.fromEntries(FIELDS.map((field) => [field, contactError(field, contact[field])]));
    setErrors(found);
    setProblem('');
    const first = FIELDS.find((field) => found[field]);
    if (first) {
      form.current!.querySelector<HTMLInputElement>(`[name=${first}]`)!.focus();
      return;
    }

    const button = (event.nativeEvent as SubmitEvent).submitter as HTMLButtonElement | null;
    const outcome: Outcome = button?.value === 'decline' ? 'decline' : 'pay';
    const { message } = bag;
    // The same bag keeps its key, so trying again after a lost connection cannot make a second order
    const what = JSON.stringify([lines, gift, message]);
    if (attempt.current.what !== what) attempt.current = { key: newKey(), what };

    startPaying(async () => {
      const result = await payAction({ key: attempt.current.key, contact, lines, gift, message, outcome }).catch(
        () => ({ status: 'error' as const, error: FAILED })
      );
      if (result.status === 'paid') {
        setPaid({ lines, gift });
        bag.empty();
        router.push(`/order/${result.token}`);
        return;
      }
      if (result.status === 'declined') attempt.current = { key: '', what: '' };
      setProblem(result.status === 'declined' ? DECLINED : result.error);
    });
  }

  const field = (name: ContactField, label: string, rest: HTMLAttributes<HTMLInputElement> & { type?: string; autoComplete: string; maxLength: number }) => (
    <div className={styles.field}>
      <label htmlFor={name}>{label}</label>
      <input
        {...rest}
        id={name}
        name={name}
        required
        value={contact[name]}
        aria-invalid={!!errors[name]}
        aria-describedby={errors[name] ? `${name}-error` : undefined}
        onChange={(event) => {
          setContact((current) => ({ ...current, [name]: event.target.value }));
          if (errors[name]) check(name, event.target.value);
        }}
        onBlur={(event) => event.target.value && check(name, event.target.value)}
      />
      {errors[name] && (
        <p id={`${name}-error`} className={styles.error}>
          {errors[name]}
        </p>
      )}
    </div>
  );

  if (ready && !lines.length) {
    return (
      <section className="message">
        <h1>Your bag is empty</h1>
        <p>Add a perfume or the sample set first, then come back here.</p>
        <Link className="btn" href="/">
          See the six perfumes
        </Link>
      </section>
    );
  }

  const working = busy || !!paid;

  return (
    <div className={styles.page}>
      <form ref={form} className={styles.form} noValidate onSubmit={submit}>
        <div className={styles.head}>
          <h1>Checkout</h1>
          <button type="button" className="line" onClick={fillIn}>
            Fill in sample details
          </button>
        </div>
        <section>
          <h2>Contact</h2>
          <div>{field('email', 'Email', { type: 'email', autoComplete: 'email', maxLength: 254 })}</div>
        </section>
        <section>
          <h2>Delivery</h2>
          <div>
            {field('name', 'Full name', { autoComplete: 'name', maxLength: 120 })}
            {field('address', 'Address', { autoComplete: 'street-address', maxLength: 300 })}
            <div className={styles.pair}>
              {field('city', 'City', { autoComplete: 'address-level2', maxLength: 120 })}
              {field('postal', 'Postal code', { autoComplete: 'postal-code', maxLength: 4, inputMode: 'numeric' })}
            </div>
          </div>
        </section>
        <section>
          <h2>Gift</h2>
          <GiftBox className={styles.gift} sizes="(max-width: 900px) 92vw, 30vw" />
        </section>
        <section>
          <h2>Payment</h2>
          <div>
            <p>This is a test payment. You choose how it ends, and no card is needed.</p>
            <p className={styles.problem} role="alert">
              {problem}
            </p>
            <div className={styles.pay}>
              <button ref={pay} className="btn" value="pay" data-on={working || undefined} disabled={working || !ready}>
                {working ? 'One moment' : `Pay ${ready ? formatPrice(total) : ''}`}
              </button>
              <button className="line" value="decline" disabled={working || !ready}>
                Try a declined payment
              </button>
            </div>
          </div>
        </section>
      </form>
      <aside className={styles.summary} aria-label="Your order">
        <details ref={details} open>
          <summary>
            <h2>Your order</h2>
            <b>{ready && formatPrice(total)}</b>
          </summary>
          {ready && (
            <Summary lines={lines.map(({ id, quantity }) => ({ ...getProduct(id), quantity }))} gift={gift} total={total} />
          )}
        </details>
      </aside>
    </div>
  );
}

/** A random UUID. crypto.randomUUID is missing when the site is opened over plain http, for example on a phone while testing. */
function newKey() {
  const b = crypto.getRandomValues(new Uint8Array(16));
  b[6] = (b[6] & 0x0f) | 0x40;
  b[8] = (b[8] & 0x3f) | 0x80;
  const hex = Array.from(b, (n) => n.toString(16).padStart(2, '0')).join('');
  return [hex.slice(0, 8), hex.slice(8, 12), hex.slice(12, 16), hex.slice(16, 20), hex.slice(20)].join('-');
}
