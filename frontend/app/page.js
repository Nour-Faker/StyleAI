'use client';
import Link from 'next/link';
import { useEffect, useState } from 'react';
import History from '@/components/History';
import Outfit from '@/components/Outfit';
import WeatherHeadline from '@/components/WeatherHeadline';
import { getHistory, getProfile, getTodaysOutfit, sendFeedback } from '@/lib/api';
import { OCCASIONS } from '@/lib/labels';

export default function TodayPage() {
  const [profile, setProfile] = useState(null);
  const [occasion, setOccasion] = useState('casual');
  const [outfit, setOutfit] = useState(null);
  const [error, setError] = useState(null);
  const [history, setHistory] = useState([]);
  const [busy, setBusy] = useState(false);
  const [attempt, setAttempt] = useState(0); // changes to ask for the outfit again

  useEffect(() => {
    getProfile().then(setProfile, () => {}); // the outfit request reports connection errors
    getHistory().then(setHistory, () => {});
  }, []);

  useEffect(() => {
    let stale = false;
    getTodaysOutfit(occasion).then(
      (result) => !stale && setOutfit(result),
      (e) => !stale && setError(e),
    );
    return () => {
      stale = true;
    };
  }, [occasion, attempt]);

  const reload = () => {
    setOutfit(null);
    setError(null);
    setAttempt((n) => n + 1);
  };

  const chooseOccasion = (value) => {
    setOutfit(null);
    setError(null);
    setOccasion(value);
  };

  const giveFeedback = async (feedback) => {
    setBusy(true);
    try {
      const updated = await sendFeedback(outfit.id, feedback);
      if (feedback === 'skip') reload();
      else setOutfit(updated);
      setHistory(await getHistory());
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  };

  return (
    <>
      <div className="min-h-12 sm:min-h-16">
        {profile && <WeatherHeadline profile={profile} onChange={setProfile} />}
      </div>

      <fieldset className="mt-6 mb-8">
        <legend className="sr-only">Occasion</legend>
        <div className="flex flex-wrap gap-2">
          {OCCASIONS.map(([value, text]) => (
            <label key={value} className="btn has-checked:border-ink has-checked:bg-ink has-checked:text-white has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-pine">
              <input
                type="radio"
                name="occasion"
                className="sr-only"
                checked={occasion === value}
                disabled={busy}
                onChange={() => chooseOccasion(value)}
              />
              {text}
            </label>
          ))}
        </div>
      </fieldset>

      <div aria-live="polite">
        {error ? (
          <div className="max-w-xl rounded-lg border border-line bg-card p-6">
            <p className="text-lg">{error.message}</p>
            <div className="mt-4">
              {error.status === 409 ? (
                <Link href="/wardrobe" className="btn btn-primary">Compléter ma garde-robe</Link>
              ) : (
                <button className="btn btn-primary" onClick={reload}>Réessayer</button>
              )}
            </div>
          </div>
        ) : outfit ? (
          <Outfit outfit={outfit} busy={busy} onFeedback={giveFeedback} />
        ) : (
          <p className="py-16 text-soft">Je compose ta tenue…</p>
        )}
      </div>

      <History outfits={history} />
    </>
  );
}
