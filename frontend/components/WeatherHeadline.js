'use client';
import { useState } from 'react';
import { setCity } from '@/lib/api';
import { label } from '@/lib/labels';

// "10° et nuageux à Paris", where the city can be changed
export default function WeatherHeadline({ profile, onChange }) {
  const [editing, setEditing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  const save = async (event) => {
    event.preventDefault();
    const city = new FormData(event.currentTarget).get('city').trim();
    setSaving(true);
    setError('');
    try {
      onChange(await setCity(city));
      setEditing(false);
    } catch (e) {
      setError(e.message);
    } finally {
      setSaving(false);
    }
  };

  const { city, weather } = profile;
  return (
    <div>
      <h1 className="title text-4xl sm:text-6xl">
        {weather ? `${weather.temperature_c}° et ${label(weather.condition)} à ` : 'Aujourd’hui à '}
        <button
          type="button"
          onClick={() => setEditing(!editing)}
          aria-expanded={editing}
          aria-label={`${city}, changer de ville`}
          className="text-pine underline decoration-2 underline-offset-8 hover:decoration-4"
        >
          {city}
        </button>
      </h1>
      {!weather && <p className="mt-3 text-soft">Météo indisponible : la tenue n’en tient pas compte.</p>}
      {editing && (
        <form onSubmit={save} className="mt-5 flex max-w-md flex-wrap gap-2">
          <label htmlFor="city" className="w-full text-sm font-medium">
            Ta ville
          </label>
          <input id="city" name="city" defaultValue={city} required minLength={2} maxLength={100} autoFocus className="field flex-1" />
          <button className="btn btn-primary" disabled={saving}>
            {saving ? 'Recherche…' : 'Enregistrer'}
          </button>
          {error && <p role="alert" className="w-full text-sm text-alert">{error}</p>}
        </form>
      )}
    </div>
  );
}
