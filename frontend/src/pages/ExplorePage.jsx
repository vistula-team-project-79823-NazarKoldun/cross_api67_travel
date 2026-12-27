import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../app.jsx';
import { getPublicTrips, getPartnerTrips } from '../api.js';
import useTitle from '../hooks/useTitle.js';
import { IconCompass } from '../components/icons.jsx';

function TripCard({ trip, source, external }) {
  const [broken, setBroken] = useState(false);
  return (
    <article id={external ? undefined : trip.id} className={`offer-card ${external ? 'is-external' : ''}`}>
      <div className="ticket-photo">
        {trip.image_url && !broken ? (
          <img src={trip.image_url} alt="" onError={() => setBroken(true)} />
        ) : (
          <div className="ticket-photo-placeholder"><IconCompass width={30} height={30} /></div>
        )}
      </div>
      <div className="ticket-body">
        <div><span className={`badge ${external ? 'badge-terra' : 'badge-teal'}`}>{source}</span></div>
        <h3 className="ticket-name">{trip.name}</h3>
        {trip.description && <p className="ticket-desc">{trip.description}</p>}
        {external && trip.url && (
          <a className="offer-link" href={trip.url} target="_blank" rel="noreferrer">View on partner site ↗</a>
        )}
      </div>
    </article>
  );
}

function Section({ title, sub, children }) {
  return (
    <section className="offer-section">
      <h2 className="offer-title">{title}</h2>
      <p className="offer-sub">{sub}</p>
      {children}
    </section>
  );
}

function Notice({ title, children }) {
  return (
    <div className="empty-state offer-notice">
      <div className="empty-state-title">{title}</div>
      <p className="empty-state-sub">{children}</p>
    </div>
  );
}

const PARTNER_NOTICE = {
  ok: ['Nothing here yet', 'The partner has not published anything.'],
  unavailable: ['Partner is temporarily unavailable', 'Our own trips keep working. Try again in a few minutes.'],
  not_configured: ['Partner is not connected', 'Items from the partner application will appear here.'],
};

export default function ExplorePage() {
  useTitle('Explore');
  const { token } = useAuth();
  const navigate = useNavigate();
  // null = still loading. The two sections load independently, so a slow
  // partner never holds up our own trips.
  const [local, setLocal] = useState(null);
  const [localError, setLocalError] = useState(false);
  const [partner, setPartner] = useState(null);

  useEffect(() => {
    getPublicTrips().then(setLocal).catch(() => setLocalError(true));
    getPartnerTrips()
      .then(setPartner)
      .catch(() => setPartner({ source: 'Partner', status: 'unavailable', items: [] }));
  }, []);

  // Links like /explore#<id> come from the partner site.
  useEffect(() => {
    const id = window.location.hash.slice(1);
    if (local && id) document.getElementById(id)?.scrollIntoView({ block: 'center' });
  }, [local]);

  return (
    <div className="app-layout">
      <header className="topbar">
        <div className="topbar-logo"><IconCompass width={18} height={18} /> Travel Planner</div>
        <div className="topbar-actions">
          <button className="btn btn-ghost btn-sm" onClick={() => navigate(token ? '/' : '/login')}>
            {token ? 'My projects' : 'Sign in'}
          </button>
        </div>
      </header>

      <main className="main-content">
        <div className="page-eyebrow">Explore</div>
        <h1 className="page-title">Trips and partner offers</h1>

        <Section title="Our trips" sub="Published by Travel Planner users, stored in our own database.">
          {localError ? (
            <Notice title="Could not load trips">Please refresh the page.</Notice>
          ) : !local ? (
            <div className="spinner" />
          ) : local.length === 0 ? (
            <Notice title="No public trips yet">Tick “Public trip” in a project to show it here.</Notice>
          ) : (
            <div className="offer-grid">
              {local.map((t) => <TripCard key={t.id} trip={t} source="Travel Planner" />)}
            </div>
          )}
        </Section>

        <Section
          title="Partner offers"
          sub={`Loaded live from ${partner ? partner.source : 'the partner'} through its REST API.`}
        >
          {!partner ? (
            <div className="spinner" />
          ) : partner.items.length === 0 ? (
            <Notice title={PARTNER_NOTICE[partner.status][0]}>{PARTNER_NOTICE[partner.status][1]}</Notice>
          ) : (
            <div className="offer-grid">
              {partner.items.map((t) => <TripCard key={t.id} trip={t} source={partner.source} external />)}
            </div>
          )}
        </Section>
      </main>
    </div>
  );
}
