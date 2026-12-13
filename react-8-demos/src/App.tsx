import React, { useState, useEffect, useRef } from "react";
import { HashRouter, Routes, Route, Link, useLocation, useNavigate } from "react-router-dom";
import { motion, useScroll, useTransform, AnimatePresence } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "@/components/ui/accordion";

/* ============================================================
   VRAI LOGO A.B SOLUTIONS — hexagone + flèche verte montante
   ============================================================ */
function ABLogo({ size = 44, mono = false, light = false }) {
  const hexBorder = mono ? (light ? "#ffffff" : "#0b2740") : "#ffffff";
  const arrow = mono ? (light ? "#ffffff" : "#35d07f") : "#35d07f";
  const t1 = light ? "#ffffff" : "#0b2740";
  const t2 = light ? "rgba(255,255,255,.7)" : "#35d07f";
  const hex = size * 0.95;
  return (
    <div className="flex items-center gap-2.5 select-none">
      <svg width={hex} height={hex * 1.08} viewBox="0 0 100 112" aria-label="A.B Solutions">
        {/* hexagone */}
        <path d="M50 2 L96 28 L96 84 L50 110 L4 84 L4 28 Z" fill="none" stroke={hexBorder} strokeWidth="6" strokeLinejoin="round" />
        {/* flèche verte montante */}
        <path d="M50 86 L50 38 M50 30 L34 48 M50 30 L66 48" stroke={arrow} strokeWidth="9" strokeLinecap="round" strokeLinejoin="round" fill="none" />
      </svg>
      <div className="leading-tight">
        <div className="font-extrabold tracking-wide" style={{ color: t1, fontSize: size * 0.36 }}>
          A.B <span style={{ color: t2 }}>SOLUTIONS</span>
        </div>
        <div className="uppercase tracking-wide font-semibold opacity-70" style={{ color: t1, fontSize: size * 0.19, maxWidth: size * 4.6 }}>
          Création de sites internet pour artisans &amp; TPE/PME
        </div>
      </div>
    </div>
  );
}

/* Photos illustratives libres de droits (Unsplash) — un visuel par métier */
const PHOTOS = {
  restaurant: "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=1400&q=70",
  coiffeur: "https://images.unsplash.com/photo-1522337660856-8dfe7b0e8cad?auto=format&fit=crop&w=1400&q=70",
  plombier: "https://images.unsplash.com/photo-1581093450021-4a7461154474?auto=format&fit=crop&w=1400&q=70",
  avocat: "https://images.unsplash.com/photo-1589829545856-10b9a93556a9?auto=format&fit=crop&w=1400&q=70",
  medecin: "https://images.unsplash.com/photo-1576091160550-2173dba9997e?auto=format&fit=crop&w=1400&q=70",
  immobilier: "https://images.unsplash.com/photo-1560518883-b374888d855f?auto=format&fit=crop&w=1400&q=70",
  fitness: "https://images.unsplash.com/photo-1571902943202-507ec2618e8f?auto=format&fit=crop&w=1400&q=70",
  agence: "https://images.unsplash.com/photo-1522071820081-009f0129c71c?auto=format&fit=crop&w=1400&q=70",
};

/* srcSet responsive pour les photos Unsplash (w=640/960/1400) */
function srcSetUnsplash(url: string) {
  return [640, 960, 1400]
    .map((w) => `${url.replace(/([?&])w=\d+/, `$1w=${w}`)} ${w}w`)
    .join(", ");
}

/* Vidéo YouTube du site — remplacez l'ID ci-dessous par celui de votre vidéo */
const YOUTUBE_ID = "ScMzIvxBSi4";

/* ============================================================
   DONNÉES DES 8 DÉMOS — chaque métier = un site complet autonome
   ============================================================ */
const DEMOS = {
  restaurant: {
    slug: "restaurant",
    metier: "Restaurant / Pizzeria",
    emoji: "🍕",
    brand: "Trattoria dal Sole",
    tagline: "La vraie cuisine italienne, à deux pas de chez vous",
    theme: { bg: "#1a1210", accent: "#e8a33d", accent2: "#c0392b", soft: "#fdf6ec", kind: "dark" },
    heroImg: "linear-gradient(135deg,#3b2417 0%,#7a3b1e 45%,#d98324 100%)",
    nav: ["Le Menu", "La Carte", "Réserver", "Avis"],
    services: [
      { t: "Pizzas au feu de bois", d: "Pâte maturée 48 h, ingredients importés de Naples." },
      { t: "Pâtes fraîches maison", d: "Faites chaque matin par le chef Antonio." },
      { t: "Sélection de vins", d: "Plus de 40 références italiennes en cave." },
      { t: "Traiteur & privatisation", d: "Anniversaires, repas d'entreprise, événements." },
    ],
    menu: [
      { cat: "Antipasti", items: [["Bruschetta al pomodoro", "8,50 €"], ["Burrata & jambon de parme", "14,00 €"], ["Vitello tonnato", "12,50 €"]] },
      { cat: "Pizze", items: [["Margherita DOP", "11,00 €"], ["Diavola piccante", "13,50 €"], ["Tartufo cremafunghi", "16,00 €"], ["Quattro formaggi", "14,00 €"]] },
      { cat: "Dolci", items: [["Tiramisu maison", "7,00 €"], ["Panna cotta fruits rouges", "6,50 €"]] },
    ],
    cta: { primary: "Réserver une table", secondary: "Voir le menu" },
    reviews: [
      { n: "Sophie M.", r: 5, t: "La meilleure pizza du quartier, service impeccable. On réserve chaque vendredi !" },
      { n: "Karim B.", r: 5, t: "Cadre chaleureux, tiramisu incroyable. Rapport qualité-prix excellent." },
      { n: "Élodie R.", r: 4.5, t: "Pâtes fraîches un vrai régal, petite attente le samedi mais ça valait le coup." },
    ],
    hours: "Mar–Dim · 12h–14h30 / 19h–22h30",
    stats: [["4,8/5", "note Google"], ["480+", "avis clients"], ["48 h", "pâte maturée"]],
  },
  coiffeur: {
    slug: "coiffeur",
    metier: "Salon de coiffure / Spa",
    emoji: "💈",
    brand: "Studio Lumen — Coiffure & Spa",
    tagline: "Votre style, notre signature",
    theme: { bg: "#f7f3ee", accent: "#b07d4b", accent2: "#2f2a26", soft: "#ffffff", kind: "light" },
    heroImg: "linear-gradient(135deg,#efe2d5 0%,#c9a179 60%,#8a6440 100%)",
    nav: ["Prestations", "L'équipe", "Tarifs", "Réserver"],
    services: [
      { t: "Coupe & styling", d: "Diagnostic offert, coupe personnalisée et coiffage." },
      { t: "Coloration végétale", d: "Balayage, ombré, couleurs douces certifiées bio." },
      { t: "Soins spa capillaire", d: "Ritels réparateurs, botox capillaire, massage du crâne." },
      { t: "Beauty corners", d: "Chignon mariée, maquillage, onglerie partner." },
    ],
    slots: ["09:00", "09:45", "10:30", "11:15", "14:00", "14:45", "15:30", "16:15", "17:00"],
    cta: { primary: "Prendre rendez-vous", secondary: "Voir l'équipe" },
    reviews: [
      { n: "Nadia F.", r: 5, t: "Première fois qu'on m'écoute vraiment sur ce que je veux. Résultat sublime." },
      { n: "Julien T.", r: 5, t: "Réservation en ligne ultra simple, ambiance détente au top." },
      { n: "Sarah L.", r: 5, t: "Balayage parfait et soins naturels, mon salon de confiance." },
    ],
    hours: "Lun–Sam · 9h–19h",
    stats: [["4,9/5", "note Google"], ["2 400+", "clients fidèles"], "−34 %", "de temps d'attente"],
    statsFix: [["4,9/5", "note Google"], ["2 400+", "clients fidèles"], ["24 h", "confirmation SMS"]],
  },
  plombier: {
    slug: "plombier",
    metier: "Plombier / Artisan",
    emoji: "🔧",
    brand: "Plomberie Martin & Fils",
    tagline: "Dépannage en 45 min, devis gratuit, travail garanti",
    theme: { bg: "#0e1620", accent: "#ff7a1a", accent2: "#38bdf8", soft: "#f1f7fc", kind: "dark" },
    heroImg: "linear-gradient(135deg,#0b1220 0%,#12324f 55%,#2f80c0 100%)",
    nav: ["Urgence", "Services", "Zone", "Devis"],
    services: [
      { t: "Dépannage 24h/24", d: "Fuite,WC bouchés, panne chaudière : intervention express." },
      { t: "Rénovation salle de bain", d: "Conception 3D, pose, carrelage — clé en main." },
      { t: "Chauffe-eau & chaudière", d: "Installation, entretien annuel, désembouage." },
      { t: "Détection de fuites", d: "Caméra thermique, sans destruction, rapport photo." },
    ],
    badges: ["Assuré décennale", "RGE QualiPAC", "Devis sous 24 h", "Garantie 2 ans"],
    cta: { primary: "Appeler maintenant", secondary: "Demander un devis" },
    reviews: [
      { n: "Michel D.", r: 5, t: "Fuite un dimanche soir, intervenant en 30 minutes. Sauvés !" },
      { n: "Aïcha K.", r: 5, t: "Salle de bain rénovée impeccable, prix respecté au centime." },
      { n: "Pierre V.", r: 4.5, t: "Professionnel, propre, explique tout. Je recommande." },
    ],
    hours: "24h/24 — 7j/7",
    stats: [["45 min", "délai moyen"], ["15 ans", "d'expérience"], ["100 %", "devis gratuit"]],
  },
  avocat: {
    slug: "avocat",
    metier: "Avocat / Cabinet juridique",
    emoji: "⚖️",
    brand: "Cabinet Moreau & Associés",
    tagline: "Défendre vos droits avec exigence et discrétion",
    theme: { bg: "#101623", accent: "#c8a24a", accent2: "#8b98b8", soft: "#f5f2ea", kind: "dark" },
    heroImg: "linear-gradient(135deg,#0c1120 0%,#1e2c4a 60%,#3a4f7c 100%)",
    nav: ["Domaines", "Le Cabinet", "Honoraires", "Contact"],
    services: [
      { t: "Droit de la famille", d: "Divorce, garde d'enfants, successions sensibles." },
      { t: "Droit du travail", d: "Licenciement, harcèlement, négociation de sorties." },
      { t: "Droit des affaires", d: "Création, contrats, contentieux commercial." },
      { t: "Pénal & victimes", d: "Assistance immédiate, défense devant toutes juridictions." },
    ],
    faq: [
      { q: "Puis-je obtenir un premier rendez-vous gratuit ?", a: "Oui : le premier entretien de 30 minutes est offert, en cabinet ou en visioconférence, sans engagement." },
      { q: "Comment sont calculés les honoraires ?", a: "Honoraires fixes ou au temps passé, toujours communiqués par convention signée avant toute intervention." },
      { q: "Mes échanges sont-ils confidentiels ?", a: "Absolument. Le secret professionnel couvre l'intégralité de nos échanges, y compris les échanges en ligne." },
    ],
    cta: { primary: "Prendre conseil", secondary: "Nos domaines" },
    reviews: [
      { n: "Claire B.", r: 5, t: "Écoute, clarté et résultats. Mon dossier a été mené avec un grand professionnalisme." },
      { n: "Hakim S.", r: 5, t: "Rassurant et redoutablement efficace en contentieux." },
      { n: "Anonyme", r: 5, t: "Discrétion totale sur une affaire familiale délicate. Merci." },
    ],
    hours: "Lun–Ven · 9h–19h",
    stats: [["25 ans", "d'expérience"], ["1 200+", "dossiers traités"], ["93 %", "issues favorables"]],
  },
  medecin: {
    slug: "medecin",
    metier: "Médecin / Clinique",
    emoji: "🩺",
    brand: "Centre Médical Saint-Cœur",
    tagline: "Des soins humains, proches de vous, 7 jours sur 7",
    theme: { bg: "#f4f9fb", accent: "#0e8ba0", accent2: "#2563eb", soft: "#ffffff", kind: "light" },
    heroImg: "linear-gradient(135deg,#dff2f7 0%,#7ec8dd 55%,#2a86ad 100%)",
    nav: ["Spécialités", "Praticiens", "Téléconsultation", "RDV"],
    services: [
      { t: "Médecine générale", d: "Consultations sur rendez-vous, suivi des patients chroniques." },
      { t: "Téléconsultation", d: "Un médecin en visio en moins de 15 minutes, ordonnance envoyée." },
      { t: "Laboratoire & vaccins", d: "Analyses sur place, vaccination et bilans de santé." },
      { t: "Suivi pédiatrique", d: "Cabinet enfant dédié, pédiatre disponible 6j/7." },
    ],
    doctors: [
      { n: "Dr Camille Ferrand", s: "Médecine générale" },
      { n: "Dr Youssef Amrani", s: "Cardiologie" },
      { n: "Dr Léa Dubois", s: "Pédiatrie" },
    ],
    cta: { primary: "Prendre rendez-vous", secondary: "Téléconsultation" },
    reviews: [
      { n: "Véronique P.", r: 5, t: "Prise de RDV en ligne très simple, aucune attente. Bravo." },
      { n: "Marc L.", r: 5, t: "La téléconsultation m'a évité 2 h de trajet. Ordannance immédiate." },
      { n: "Famille N.", r: 4.5, t: "Pédiatre adorable avec les enfants, cabinet rassurant." },
    ],
    hours: "Lun–Dim · 8h–20h",
    stats: [["7j/7", "ouverture"], ["< 15 min", "téléconsultation"], ["12", "praticiens"]],
  },
  immobilier: {
    slug: "immobilier",
    metier: "Agence immobilière",
    emoji: "🏠",
    brand: "Horizon Immobilier",
    tagline: "Votre prochaine adresse commence ici",
    theme: { bg: "#0d1b1e", accent: "#2dd4a7", accent2: "#e7c88a", soft: "#f2faf7", kind: "dark" },
    heroImg: "linear-gradient(135deg,#0f2b2e 0%,#1f5f52 55%,#3aa789 100%)",
    nav: ["Acheter", "Vendre", "Nos biens", "Estimation"],
    services: [
      { t: "Vente & achat accompagné", d: "Du premier bien visité à la signature chez le notaire." },
      { t: "Estimation gratuite", d: "Analyse du marché local en 48 h, sans engagement." },
      { t: "Gestion locative", d: "Recherche de locataires, loyers garantis, gestion totale." },
      { t: "Visites virtuelles 360°", d: "Chaque annonce boostée par une visite immersive." },
    ],
    listings: [
      { t: "Appartement 3 pièces — Lumineux avec balcon", p: "289 000 €", s: "62 m² · Lyon 3e", g: "linear-gradient(135deg,#b8d8c8,#5e8f7b)" },
      { t: "Maison 5 pièces — Jardin 400 m²", p: "445 000 €", s: "128 m² · Villeurbanne", g: "linear-gradient(135deg,#e8d5b5,#a8845a)" },
      { t: "Loft industriel rénové", p: "372 000 €", s: "85 m² · Croix-Rousse", g: "linear-gradient(135deg,#c9cdd4,#6d7480)" },
    ],
    cta: { primary: "Voir les biens", secondary: "Estimer mon bien" },
    reviews: [
      { n: "Damien G.", r: 5, t: "Vendu en 3 semaines au prix demandé. Photos et visite 360° décisives." },
      { n: "Inès H.", r: 5, t: "Premier achat sans stress, accompagnés de A à Z." },
      { n: "Bruno T.", r: 4.5, t: "Agence réactive et transparente sur les honoraires." },
    ],
    hours: "Lun–Sam · 9h–18h30",
    stats: [["96 %", "de ventes au prix"], ["21 j", "délai moyen de vente"], ["350+", "biens vendus"]],
  },
  fitness: {
    slug: "fitness",
    metier: "Salle de sport / Coach",
    emoji: "💪",
    brand: "IRONFORGE Club",
    tagline: "Transformez votre corps. Nous, on s'occupe du reste.",
    theme: { bg: "#0c0c0e", accent: "#ff2e4d", accent2: "#ffb800", soft: "#16161a", kind: "dark" },
    heroImg: "linear-gradient(135deg,#141418 0%,#5c1120 55%,#e0203a 100%)",
    nav: ["Cours", "Tarifs", "Coachs", "Essai gratuit"],
    services: [
      { t: "Coachs certifiés", d: "Programme personnalisé dès l'inscription." },
      { t: "+50 cours collectifs", d: "HIIT, spinning, yoga, boxe — planning en ligne." },
      { t: "Ouvert 24h/24", d: "Accès par badge, à toute heure, même à minuit." },
      { t: "Suivi connecté", d: "App mobile : objectifs, mesures, défis entre membres." },
    ],
    pricing: [
      { n: "Flex", p: "29 €/mois", f: ["Sans engagement", "Accès 6h–23h", "1 séance coach offerte"] },
      { n: "Pro", p: "39 €/mois", f: ["Accès 24h/24", "Cours illimités", "Programme perso", "Sauna inclus"], best: true },
      { n: "Elite", p: "59 €/mois", f: ["Tout Pro", "Coaching 2x/mois", "Bilan trimestriel", "Invité 1x/mois"] },
    ],
    cta: { primary: "Essai gratuit", secondary: "Voir les tarifs" },
    reviews: [
      { n: "Yanis C.", r: 5, t: "Ambiance de folie, je me suis remis au sport en 2 mois." },
      { n: "Chloé W.", r: 5, t: "Cours de spinning au top, coachs vraiment à l'écoute." },
      { n: "Omar D.", r: 4.5, t: "Ouvert 24h c'est la vie quand on bosse de nuit." },
    ],
    hours: "24h/24 — 7j/7",
    stats: [["1 800", "membres actifs"], ["50+", "cours/semaine"], ["−9 kg", "moyen en 3 mois*"]],
  },
  agence: {
    slug: "agence",
    metier: "Agence digitale / Startup",
    emoji: "🚀",
    brand: "Nexa — Digital Studio",
    tagline: "Nous créons des produits digitaux qui font grandir votre business",
    theme: { bg: "#0a0a12", accent: "#8b5cf6", accent2: "#22d3ee", soft: "#141422", kind: "dark" },
    heroImg: "linear-gradient(135deg,#12122a 0%,#3b2a7a 55%,#7c3aed 100%)",
    nav: ["Services", "Réalisations", "Tarifs", "Discutons"],
    services: [
      { t: "Sites web & e-commerce", d: "Next.js, headless, optimisés conversion et SEO." },
      { t: "Identité de marque", d: "Logo, design system, guideline complète." },
      { t: "Applications mobiles", d: "iOS & Android, React Native, MVP en 6 semaines." },
      { t: "Croissance & SEO", d: "Acquisition, contenu, analytics pilotés par la data." },
    ],
    cases: [
      { t: "Klyde — plateforme fintech", m: "+240 % d'inscrits en 6 mois", g: "linear-gradient(135deg,#22d3ee,#8b5cf6)" },
      { t: "Maison Oza — e-commerce", m: "1,2 M€ de CA en ligne la 1re année", g: "linear-gradient(135deg,#f472b6,#8b5cf6)" },
      { t: "Volture — app mobilité", m: "App de l'année — Apps Awards 2025", g: "linear-gradient(135deg,#facc15,#f97316)" },
    ],
    cta: { primary: "Discutons de votre projet", secondary: "Voir nos réalisations" },
    reviews: [
      { n: "CEO — Klyde", r: 5, t: "Une équipe qui pense business avant pixels. Résultats au-delà des attentes." },
      { n: "Fondatrice — Maison Oza", r: 5, t: "Ils ont compris notre marque mieux que nous. Le site convertit fou." },
      { n: "CTO — Volture", r: 5, t: "MVP livré en avance, code impeccable. On continue avec eux." },
    ],
    hours: "Lun–Ven · 9h–18h",
    stats: [["120+", "projets livrés"], ["4,9/5", "satisfaction"], ["x3,2", "ROI moyen clients"]],
  },
};

const ORDER = ["restaurant", "coiffeur", "plombier", "avocat", "medecin", "immobilier", "fitness", "agence"];

/* ============================================================
   COMPOSANTS GÉNÉRIQUES
   ============================================================ */
function Stars({ n, color }) {
  return (
    <div className="flex gap-0.5">
      {[1, 2, 3, 4, 5].map((i) => (
        <span key={i} style={{ color: i <= Math.round(n) ? color : "rgba(128,128,128,.35)" }}>★</span>
      ))}
    </div>
  );
}

function Reveal({ children, delay = 0, y = 28, className = "" }) {
  return (
    <motion.div
      initial={{ opacity: 0, y }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-60px" }}
      transition={{ duration: 0.7, delay, ease: [0.22, 1, 0.36, 1] }}
      className={className}
    >
      {children}
    </motion.div>
  );
}

function CountUp({ to, suffix = "", prefix = "", duration = 1600 }) {
  const [val, setVal] = useState<string | number>(0);
  const ref = useRef(null);
  const started = useRef(false);
  useEffect(() => {
    const onScroll = () => {
      if (ref.current && !started.current && ref.current.getBoundingClientRect().top < window.innerHeight * 0.85) {
        started.current = true;
        const t0 = performance.now();
        const tick = (t) => {
          const p = Math.min(1, (t - t0) / duration);
          const eased = 1 - Math.pow(1 - p, 3);
          const num = parseFloat(to.replace(",", "."));
          const isDec = to.includes(",") || to.includes(".");
          setVal(isDec ? (num * eased).toFixed(1).replace(".", ",") : Math.round(num * eased));
          if (p < 1) requestAnimationFrame(tick);
          else setVal(to);
        };
        requestAnimationFrame(tick);
      }
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
    return () => window.removeEventListener("scroll", onScroll);
  }, [to, duration]);
  return (
    <span ref={ref}>
      {prefix}
      {val}
      {suffix}
    </span>
  );
}

function FakePhoto({ gradient, label, icon, h = "h-56", img = null }) {
  const [err, setErr] = useState(false);
  return (
    <div className={`relative overflow-hidden rounded-2xl ${h}`} style={{ background: gradient }}>
      {img && !err ? (
        <img src={img} srcSet={srcSetUnsplash(img)} sizes="(max-width: 768px) 100vw, 50vw" width={900} height={600} alt={label} loading="lazy" onError={() => setErr(true)}
          className="absolute inset-0 w-full h-full object-cover" />
      ) : (
        <>
          <div className="absolute inset-0 opacity-25" style={{ backgroundImage: "radial-gradient(circle at 30% 30%, rgba(255,255,255,.5) 0, transparent 45%), radial-gradient(circle at 75% 70%, rgba(255,255,255,.35) 0, transparent 40%)" }} />
          <div className="absolute inset-0 flex items-center justify-center">
            <span className="text-6xl drop-shadow-lg" role="img">{icon}</span>
          </div>
        </>
      )}
      <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/65 to-transparent p-3">
        <span className="text-white/95 text-sm font-medium">{label}</span>
      </div>
    </div>
  );
}

/* ============================================================
   PAGE D'ACCUEIL — AB SOLUTIONS
   ============================================================ */
function Home() {
  const [demo, setDemo] = useState(null);
  const navigate = useNavigate();
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 overflow-x-hidden">
      {/* Barre de démo flottante */}
      <div className="fixed bottom-5 left-1/2 -translate-x-1/2 z-50">
        <AnimatePresence>
          {demo ? (
            <motion.div
              initial={{ opacity: 0, y: 20, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 20, scale: 0.95 }}
              className="flex items-center gap-3 rounded-full border border-[#35d07f]/50 bg-slate-900/95 backdrop-blur px-5 py-3 shadow-2xl shadow-#35d07f]/10"
            >
              <span className="text-xl">{DEMOS[demo].emoji}</span>
              <span className="text-sm hidden sm:inline text-slate-300">
                Vous êtes sur la démo <b className="text-white">{DEMOS[demo].brand}</b>
              </span>
              <Button size="sm" onClick={() => navigate(`/demo/${demo}`)} className="rounded-full bg-gradient-to-r from-[#35d07f] to-[#1a9e6a] hover:opacity-90 text-slate-950 font-bold">
                Visiter le site complet →
              </Button>
              <button onClick={() => setDemo(null)} className="text-slate-400 hover:text-white ml-1 text-lg leading-none">×</button>
            </motion.div>
          ) : null}
        </AnimatePresence>
      </div>

      {/* Nav */}
      <header className="sticky top-0 z-40 border-b border-white/10 bg-slate-950/80 backdrop-blur-xl">
        <div className="max-w-7xl mx-auto px-5 h-16 flex items-center justify-between">
          <ABLogo size={40} />
          <nav className="hidden md:flex items-center gap-7 text-sm text-slate-300">
            <a href="#demos" className="hover:text-white transition">Démos</a>
            <a href="#methode" className="hover:text-white transition">Méthode</a>
            <a href="#resultats" className="hover:text-white transition">Résultats</a>
            <a href="#contact" className="hover:text-white transition">Contact</a>
          </nav>
          <div className="flex items-center gap-3">
            <a href="https://absolutionsweb.fr" target="_blank" rel="noreferrer" className="hidden sm:inline text-sm text-slate-300 hover:text-white">🌐 absolutionsweb.fr</a>
            <a href="#contact">
              <Button className="rounded-full bg-gradient-to-r from-[#35d07f] to-[#2f9be0] text-slate-950 font-bold hover:opacity-90">
                Démarrer mon projet
              </Button>
            </a>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="relative overflow-hidden">
        {/* lignes géométriques vertes animées (identité du site d'origine) */}
        <svg className="absolute inset-0 w-full h-full opacity-30" preserveAspectRatio="none" viewBox="0 0 100 100">
          <motion.path d="M0 80 L25 55 L45 70 L70 40 L100 60" fill="none" stroke="#35d07f" strokeWidth="0.35"
            initial={{ pathLength: 0 } as any} animate={{ pathLength: 1 } as any} transition={{ duration: 2.4, ease: "easeInOut" }} />
          <motion.path d="M0 95 L30 72 L55 85 L80 58 L100 78" fill="none" stroke="#35d07f" strokeWidth="0.25"
            initial={{ pathLength: 0 } as any} animate={{ pathLength: 1 } as any} transition={{ duration: 2.8, delay: 0.4, ease: "easeInOut" }} />
          <motion.path d="M0 30 L20 12 L50 25 L75 8 L100 20" fill="none" stroke="#2f9be0" strokeWidth="0.2"
            initial={{ pathLength: 0 } as any} animate={{ pathLength: 1 } as any} transition={{ duration: 3.2, delay: 0.8, ease: "easeInOut" }} />
        </svg>
        <div className="absolute inset-0" style={{ background: "radial-gradient(900px 420px at 15% 0%, rgba(53,208,127,.16), transparent 60%), radial-gradient(800px 420px at 85% 20%, rgba(47,155,224,.14), transparent 60%)" }} />
        <div className="max-w-6xl mx-auto px-5 pt-24 pb-20 text-center relative">
          <motion.div initial={{ opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.8 }}>
            <Badge className="mb-6 rounded-full border-[#35d07f]/50 bg-[#35d07f]/10 text-[#7ee8ae] hover:bg-[#35d07f]/15 px-4 py-1.5">
              ⚡ 8 démos métiers prêtes à être visitées
            </Badge>
            <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight leading-[1.05]">
              Votre futur site web,
              <br />
              <span className="bg-gradient-to-r from-[#7ee8ae] via-[#35d07f] to-[#1a9e6a] bg-clip-text text-transparent">avant même de le commander.</span>
            </h1>
            <p className="mt-6 text-lg md:text-xl text-slate-300 max-w-2xl mx-auto">
              AB Solutions conçoit des sites qui signent des clients. Choisissez votre métier ci-dessous :
              vous entrez dans <b className="text-white">un site complet déjà réalisé pour vous</b> — votre marque, vos couleurs, vos clients.
            </p>
            <div className="mt-9 flex flex-wrap justify-center gap-4">
              <a href="#demos">
                <Button size="lg" className="rounded-full bg-gradient-to-r from-[#35d07f] to-[#1a9e6a] text-slate-950 font-bold text-base px-8 hover:opacity-90">
                  Découvrir les 8 démos ↓
                </Button>
              </a>
              <a href="#contact">
                <Button size="lg" variant="outline" className="rounded-full border-white/20 text-white hover:bg-white/10 text-base px-8">
                  Parler à un expert
                </Button>
              </a>
            </div>
            <div className="mt-14 grid grid-cols-2 md:grid-cols-4 gap-4 max-w-3xl mx-auto">
              {[["100/100", "PageSpeed visé"], ["< 2 s", "chargement"], ["8", "secteurs couverts"], ["3x", "plus de contacts*"]].map(([a, b]) => (
                <div key={b} className="rounded-2xl border border-white/10 bg-white/5 px-4 py-4 backdrop-blur">
                  <div className="text-2xl font-extrabold text-[#7ee8ae]">{a}</div>
                  <div className="text-xs text-slate-400 mt-1">{b}</div>
                </div>
              ))}
            </div>
          </motion.div>
        </div>
      </section>

      {/* Grille 8 démos */}
      <section id="demos" className="max-w-7xl mx-auto px-5 py-20">
        <Reveal className="text-center mb-12">
          <h2 className="text-3xl md:text-5xl font-extrabold">Cliquez sur votre métier. <span className="text-[#35d07f]">Visitez votre site.</span></h2>
          <p className="text-slate-400 mt-4 max-w-2xl mx-auto">
            Chaque tuile ouvre un site complet : accueil, services, galerie, réservation, avis clients, contact.
            Ce n'est pas une maquette — c'est déjà votre vitrine.
          </p>
        </Reveal>
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {ORDER.map((k, i) => {
            const d = DEMOS[k];
            return (
              <Reveal key={k} delay={i * 0.06}>
                <motion.button
                  onClick={() => setDemo(k)}
                  whileHover={{ y: -8, scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  className="w-full text-left rounded-3xl overflow-hidden border border-white/10 bg-slate-900 group cursor-pointer"
                >
                  <div className="h-36 relative overflow-hidden" style={{ background: d.heroImg }}>
                    <img src={PHOTOS[k]} srcSet={srcSetUnsplash(PHOTOS[k])} sizes="(max-width: 768px) 100vw, 33vw" width={640} height={360} alt={d.metier} loading="lazy"
                      className="absolute inset-0 w-full h-full object-cover transition-transform duration-700 group-hover:scale-110"
                      onError={(e) => { (e.currentTarget as HTMLImageElement).style.display = "none"; }} />
                    <div className="absolute inset-0 flex items-center justify-center">
                      <span className="text-5xl drop-shadow-xl group-hover:scale-125 transition-transform duration-500">{d.emoji}</span>
                    </div>
                    <div className="absolute top-3 right-3">
                      <Badge className="bg-black/40 text-white border-white/20 backdrop-blur">Démo</Badge>
                    </div>
                  </div>
                  <div className="p-5">
                    <div className="font-bold text-lg group-hover:text-[#35d07f] transition-colors">{d.metier}</div>
                    <div className="text-sm text-slate-400 mt-1 line-clamp-2">{d.tagline}</div>
                    <div className="mt-4 flex items-center gap-2 text-sm font-semibold text-[#35d07f] opacity-0 group-hover:opacity-100 transition-opacity">
                      Visiter le site complet →
                    </div>
                  </div>
                </motion.button>
              </Reveal>
            );
          })}
        </div>
      </section>

      {/* Bandeau défilant métiers */}
      <section className="py-6 border-y border-white/10 bg-[#0b2740] overflow-hidden">
        <div className="marquee flex gap-8 whitespace-nowrap text-sm font-semibold tracking-widest uppercase text-[#7ee8ae]">
          {[...Array(2)].map((_, r) => (
            <div key={r} className="flex gap-8 shrink-0 marquee-track">
              {["🍕 Restaurant", "💈 Coiffeur & Spa", "🔧 Plombier", "⚖️ Avocat", "🩺 Médecin", "🏠 Immobilier", "💪 Salle de sport", "🚀 Agence digitale"].map((m) => (
                <span key={m} className="flex items-center gap-2">{m} <span className="text-white/30">◆</span></span>
              ))}
            </div>
          ))}
        </div>
        <style>{`@keyframes marquee { from { transform: translateX(0); } to { transform: translateX(-50%); } } .marquee { display:flex; width:max-content; } .marquee-track { animation: marquee 28s linear infinite; }`}</style>
      </section>

      {/* Vidéo YouTube */}
      <section className="max-w-5xl mx-auto px-5 py-20">
        <Reveal className="text-center mb-10">
          <h2 className="text-3xl md:text-5xl font-extrabold">Découvrez AB Solutions <span className="text-[#35d07f]">en vidéo</span></h2>
          <p className="text-slate-400 mt-4">Comment nous créons des sites qui transforment vos visiteurs en clients.</p>
        </Reveal>
        <Reveal>
          <motion.div
            whileHover={{ scale: 1.01 }}
            className="relative rounded-3xl overflow-hidden border border-white/15 shadow-2xl shadow-[#35d07f]/10"
            style={{ aspectRatio: "16 / 9" }}
          >
            <iframe
              className="absolute inset-0 w-full h-full"
              src={`https://www.youtube-nocookie.com/embed/${YOUTUBE_ID}?rel=0`}
              title="AB Solutions — présentation"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
              allowFullScreen
            />
          </motion.div>
        </Reveal>
      </section>

      {/* Méthode */}
      <section id="methode" className="relative py-20 border-y border-white/10 bg-slate-900/50">
        <div className="max-w-6xl mx-auto px-5">
          <Reveal className="text-center mb-12">
            <h2 className="text-3xl md:text-5xl font-extrabold">Notre méthode en 4 étapes</h2>
            <p className="text-slate-400 mt-4">De l'idée à la mise en ligne en moins de 3 semaines.</p>
          </Reveal>
          <div className="grid md:grid-cols-4 gap-5">
            {[
              ["01", "Audit & stratégie", "Analyse de votre marché, de vos concurrents et de vos clients cibles."],
              ["02", "Design sur-mesure", "Maquette validée avec vous avant la moindre ligne de code."],
              ["03", "Développement", "Site rapide, responsive, optimisé SEO et Google PageSpeed."],
              ["04", "Lancement & suivi", "Mise en ligne, formation, et accompagnement commercial."],
            ].map(([n, t, d], i) => (
              <Reveal key={n} delay={i * 0.08}>
                <Card className="rounded-2xl bg-slate-900 border-white/10 h-full">
                  <CardContent className="p-6">
                    <div className="text-4xl font-extrabold bg-gradient-to-br from-[#35d07f] to-[#2f9be0] bg-clip-text text-transparent">{n}</div>
                    <div className="font-bold mt-3 text-lg">{t}</div>
                    <div className="text-sm text-slate-400 mt-2">{d}</div>
                  </CardContent>
                </Card>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* Résultats / preuve sociale */}
      <section id="resultats" className="max-w-6xl mx-auto px-5 py-20">
        <Reveal className="text-center mb-12">
          <h2 className="text-3xl md:text-5xl font-extrabold">Ils nous ont fait confiance</h2>
        </Reveal>
        <div className="grid md:grid-cols-3 gap-5">
          {[
            ["Trattoria dal Sole", "🍕", "+65 % de réservations en ligne dès le 1er mois."],
            ["Plomberie Martin & Fils", "🔧", "Devis reçus via le site : de 2 à 18 par semaine."],
            ["IRONFORGE Club", "💪", "140 essais gratuits demandés le mois du lancement."],
          ].map(([b, e, t], i) => (
            <Reveal key={b} delay={i * 0.08}>
              <Card className="rounded-2xl bg-slate-900 border-white/10 h-full">
                <CardContent className="p-6">
                  <div className="text-3xl">{e}</div>
                  <div className="font-bold mt-2">{b}</div>
                  <div className="text-slate-300 mt-2 text-sm">{t}</div>
                </CardContent>
              </Card>
            </Reveal>
          ))}
        </div>
      </section>

      {/* Contact / conversion */}
      <section id="contact" className="max-w-4xl mx-auto px-5 pb-28">
        <Reveal>
          <div className="rounded-3xl p-8 md:p-12 text-center relative overflow-hidden border border-[#35d07f]/40"
            style={{ background: "linear-gradient(135deg, rgba(53,208,127,.14), rgba(59,130,246,.14))" }}>
            <h2 className="text-3xl md:text-4xl font-extrabold">Prêt à avoir le site de vos concurrents rêvés ?</h2>
            <p className="text-slate-300 mt-3 max-w-xl mx-auto">
              Décrivez votre projet en 2 minutes. Réponse sous 24 h avec une première piste de design — offerte.
            </p>
            <form
              className="mt-8 grid sm:grid-cols-2 gap-3 max-w-xl mx-auto text-left"
              onSubmit={(e) => { e.preventDefault(); e.currentTarget.reset(); alert("Merci ! Votre demande de démonstration a bien été simulée."); }}
            >
              <Input placeholder="Votre nom" required className="bg-slate-950/60 border-white/15 rounded-xl" />
              <Input type="email" placeholder="Votre email" required className="bg-slate-950/60 border-white/15 rounded-xl" />
              <Textarea placeholder="Votre projet (métier, envies, délai…)" className="sm:col-span-2 bg-slate-950/60 border-white/15 rounded-xl min-h-24" />
              <Button type="submit" className="sm:col-span-2 rounded-full bg-gradient-to-r from-[#35d07f] to-[#1a9e6a] text-slate-950 font-bold text-base py-6 hover:opacity-90">
                Envoyer mon projet — réponse sous 24 h
              </Button>
            </form>
          </div>
        </Reveal>
      </section>

      <footer className="border-t border-white/10 py-10">
        <div className="max-w-7xl mx-auto px-5 flex flex-col md:flex-row items-center justify-between gap-5">
          <ABLogo size={36} light />
          <div className="text-sm text-slate-400">© 2026 AB Solutions — Création de sites web qui convertissent.</div>
        </div>
      </footer>
    </div>
  );
}

/* ============================================================
   PAGES DÉMO — un site complet par métier
   ============================================================ */
function StickyConversionBar({ d, theme, onBack }) {
  const [hidden, setHidden] = useState(false);
  return (
    <AnimatePresence>
      {!hidden && (
        <motion.div
          initial={{ y: 80 }}
          animate={{ y: 0 }}
          exit={{ y: 80 }}
          className="fixed bottom-0 left-0 right-0 z-50"
        >
          <div className="mx-auto max-w-5xl m-4 rounded-2xl shadow-2xl border border-white/10 backdrop-blur-xl px-5 py-3.5 flex items-center gap-4"
            style={{ background: theme.kind === "dark" ? "rgba(10,12,18,.92)" : "rgba(255,255,255,.95)" }}>
            <div className="flex-1 min-w-0">
              <div className={`font-bold truncate ${theme.kind === "dark" ? "text-white" : "text-slate-900"}`}>Ce site vous plaît ?</div>
              <div className={`text-xs truncate ${theme.kind === "dark" ? "text-white/60" : "text-slate-500"}`}>
                AB Solutions le réalise pour vous — à vos couleurs. Devis sous 24 h.
              </div>
            </div>
            <button onClick={onBack} className="text-sm font-semibold px-4 py-2 rounded-xl hover:opacity-80 transition"
              style={{ background: theme.accent, color: theme.kind === "dark" ? "#0b0b0e" : "#fff" }}>
              C'est mon site →
            </button>
            <button onClick={() => setHidden(true)} className={`text-lg leading-none ${theme.kind === "dark" ? "text-white/40 hover:text-white" : "text-slate-400 hover:text-slate-900"}`}>×</button>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}

function DemoNav({ d, theme, onBack }) {
  const dark = theme.kind === "dark";
  const fg = dark ? "#fff" : "#1a1a1a";
  return (
    <header className="sticky top-0 z-40 backdrop-blur-xl border-b" style={{ background: dark ? `${theme.bg}e6` : `${theme.bg}f0`, borderColor: dark ? "rgba(255,255,255,.08)" : "rgba(0,0,0,.08)" }}>
      <div className="max-w-6xl mx-auto px-5 h-16 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <span className="text-2xl">{d.emoji}</span>
          <div className="leading-tight">
            <div className="font-extrabold text-lg" style={{ color: fg }}>{d.brand}</div>
            <div className="text-[10px] uppercase tracking-[0.18em] opacity-60" style={{ color: fg }}>Démo réalisée par AB Solutions</div>
          </div>
        </div>
        <nav className="hidden md:flex items-center gap-6 text-sm" style={{ color: fg }}>
          {d.nav.map((n) => <a key={n} href={`#sec-${n}`} className="opacity-75 hover:opacity-100 transition">{n}</a>)}
        </nav>
        <div className="flex items-center gap-3">
          <a href="#resa" className="hidden sm:inline-flex items-center text-sm font-semibold px-4 py-2 rounded-xl hover:opacity-85 transition"
            style={{ background: theme.accent, color: dark ? "#0b0b0e" : "#fff" }}>
            {d.cta.primary} →
          </a>
          <Link to="/" title="Retour à AB Solutions"
            className="text-xs px-3 py-2 rounded-lg border opacity-70 hover:opacity-100 transition"
            style={{ color: fg, borderColor: dark ? "rgba(255,255,255,.2)" : "rgba(0,0,0,.15)" }}>
            ← AB Solutions
          </Link>
        </div>
      </div>
    </header>
  );
}

function BookingModule({ d, theme }) {
  const dark = theme.kind === "dark";
  const fg = dark ? "#fff" : "#1a1a1a";
  const sub = dark ? "rgba(255,255,255,.65)" : "rgba(0,0,0,.55)";
  const [done, setDone] = useState(false);
  const [slot, setSlot] = useState(d.slots ? d.slots[2] : null);
  const cardBg = dark ? "rgba(255,255,255,.05)" : "#fff";
  const border = dark ? "rgba(255,255,255,.1)" : "rgba(0,0,0,.08)";
  return (
    <section id="resa" className="py-20 px-5" style={{ background: dark ? "rgba(255,255,255,.03)" : "rgba(0,0,0,.02)" }}>
      <div className="max-w-4xl mx-auto">
        <Reveal className="text-center mb-10">
          <h2 className="text-3xl md:text-4xl font-extrabold" style={{ color: fg }}>{d.cta.primary}</h2>
          <p className="mt-3" style={{ color: sub }}>Réponse immédiate — sans engagement.</p>
        </Reveal>
        {done ? (
          <Reveal>
            <Card className="rounded-3xl text-center" style={{ background: cardBg, borderColor: border }}>
              <CardContent className="p-10">
                <div className="text-5xl">✅</div>
                <div className="text-xl font-bold mt-4" style={{ color: fg }}>Demande envoyée !</div>
                <div className="mt-2" style={{ color: sub }}>Vous recevrez une confirmation très rapidement{slot ? ` pour le créneau ${slot}` : ""}.</div>
              </CardContent>
            </Card>
          </Reveal>
        ) : (
          <Reveal>
            <form
              onSubmit={(e) => { e.preventDefault(); setDone(true); }}
              className="rounded-3xl p-6 md:p-8 grid sm:grid-cols-2 gap-4 border"
              style={{ background: cardBg, borderColor: border }}
            >
              <Input placeholder="Nom" required className="rounded-xl" style={{ color: fg }} />
              <Input type="tel" placeholder="Téléphone" required className="rounded-xl" style={{ color: fg }} />
              <Input type="email" placeholder="Email" className="sm:col-span-2 rounded-xl" style={{ color: fg }} />
              {d.slots && (
                <div className="sm:col-span-2">
                  <div className="text-sm font-semibold mb-2" style={{ color: fg }}>Choisir un créneau :</div>
                  <div className="flex flex-wrap gap-2">
                    {d.slots.map((s) => (
                      <button type="button" key={s} onClick={() => setSlot(s)}
                        className="px-3.5 py-2 rounded-xl text-sm font-semibold border transition"
                        style={{
                          background: slot === s ? theme.accent : "transparent",
                          color: slot === s ? (dark ? "#0b0b0e" : "#fff") : fg,
                          borderColor: slot === s ? theme.accent : border,
                        }}>
                        {s}
                      </button>
                    ))}
                  </div>
                </div>
              )}
              <Textarea placeholder={d.slug === "plombier" ? "Décrivez le problème…" : "Votre message…"} className="sm:col-span-2 rounded-xl min-h-24" style={{ color: fg }} />
              <button type="submit"
                className="sm:col-span-2 rounded-xl py-4 font-bold text-base transition hover:opacity-90"
                style={{ background: theme.accent, color: dark ? "#0b0b0e" : "#fff" }}>
                {d.cta.primary} — {d.hours}
              </button>
            </form>
          </Reveal>
        )}
      </div>
    </section>
  );
}

/* Section signature unique par métier */
function SignatureModule({ d, theme }) {
  const dark = theme.kind === "dark";
  const fg = dark ? "#fff" : "#1a1a1a";
  const sub = dark ? "rgba(255,255,255,.65)" : "rgba(0,0,0,.55)";
  const cardBg = dark ? "rgba(255,255,255,.05)" : "#fff";
  const border = dark ? "rgba(255,255,255,.1)" : "rgba(0,0,0,.08)";

  if (d.slug === "restaurant") {
    return (
      <section id="sec-La Carte" className="py-20 px-5 max-w-5xl mx-auto">
        <Reveal className="text-center mb-10">
          <h2 className="text-3xl md:text-4xl font-extrabold" style={{ color: fg }}>La carte</h2>
        </Reveal>
        <Tabs defaultValue="Pizze" className="w-full">
          <TabsList className="grid grid-cols-3 mb-8 rounded-full p-1 h-auto">
            {d.menu.map((m) => (
              <TabsTrigger key={m.cat} value={m.cat} className="rounded-full py-2.5 font-semibold" style={{ color: fg }}>{m.cat}</TabsTrigger>
            ))}
          </TabsList>
          {d.menu.map((m) => (
            <TabsContent key={m.cat} value={m.cat}>
              <div className="grid gap-3">
                {m.items.map(([n, p], i) => (
                  <Reveal key={n} delay={i * 0.05}>
                    <div className="flex items-baseline justify-between rounded-2xl border p-4 md:p-5" style={{ background: cardBg, borderColor: border }}>
                      <span className="font-semibold text-lg" style={{ color: fg }}>{n}</span>
                      <span className="font-bold" style={{ color: theme.accent }}>{p}</span>
                    </div>
                  </Reveal>
                ))}
              </div>
            </TabsContent>
          ))}
        </Tabs>
      </section>
    );
  }

  if (d.slug === "fitness") {
    return (
      <section id="sec-Tarifs" className="py-20 px-5 max-w-6xl mx-auto">
        <Reveal className="text-center mb-10">
          <h2 className="text-3xl md:text-4xl font-extrabold" style={{ color: fg }}>Tarifs sans surprise</h2>
        </Reveal>
        <div className="grid md:grid-cols-3 gap-5">
          {d.pricing.map((p, i) => (
            <Reveal key={p.n} delay={i * 0.08}>
              <Card className="rounded-3xl relative h-full" style={{ background: p.best ? theme.accent : cardBg, borderColor: p.best ? theme.accent : border }}>
                <CardContent className="p-7">
                  {p.best && <Badge className="absolute -top-3 left-1/2 -translate-x-1/2 rounded-full" style={{ background: theme.accent2, color: "#0b0b0e" }}>Le + choisi</Badge>}
                  <div className="font-extrabold text-2xl" style={{ color: p.best ? "#0b0b0e" : fg }}>{p.n}</div>
                  <div className="text-3xl font-extrabold mt-2" style={{ color: p.best ? "#0b0b0e" : theme.accent }}>{p.p}</div>
                  <ul className="mt-5 space-y-2.5">
                    {p.f.map((f) => (
                      <li key={f} className="flex gap-2 text-sm" style={{ color: p.best ? "rgba(0,0,0,.75)" : sub }}>
                        <span style={{ color: p.best ? "#0b0b0e" : theme.accent }}>✓</span> {f}
                      </li>
                    ))}
                  </ul>
                </CardContent>
              </Card>
            </Reveal>
          ))}
        </div>
        <div className="text-center mt-6 text-xs" style={{ color: sub }}>* moyenne constatée chez les membres actifs — résultats variables</div>
      </section>
    );
  }

  if (d.slug === "immobilier") {
    return (
      <section id="sec-Nos biens" className="py-20 px-5 max-w-6xl mx-auto">
        <Reveal className="text-center mb-10">
          <h2 className="text-3xl md:text-4xl font-extrabold" style={{ color: fg }}>Biens en vedette</h2>
        </Reveal>
        <div className="grid md:grid-cols-3 gap-5">
          {d.listings.map((b, i) => (
            <Reveal key={b.t} delay={i * 0.08}>
              <motion.div whileHover={{ y: -8 }} className="rounded-3xl overflow-hidden border" style={{ background: cardBg, borderColor: border }}>
                <FakePhoto gradient={b.g} label={b.s} icon="🏡" h="h-44" />
                <div className="p-5">
                  <div className="font-bold text-lg" style={{ color: fg }}>{b.t}</div>
                  <div className="mt-2 text-xl font-extrabold" style={{ color: theme.accent }}>{b.p}</div>
                  <button className="mt-4 w-full rounded-xl py-2.5 text-sm font-bold" style={{ background: theme.accent, color: dark ? "#0b0b0e" : "#fff" }}>Voir l'annonce</button>
                </div>
              </motion.div>
            </Reveal>
          ))}
        </div>
      </section>
    );
  }

  if (d.slug === "avocat") {
    return (
      <section className="py-20 px-5 max-w-3xl mx-auto">
        <Reveal className="text-center mb-8">
          <h2 className="text-3xl font-extrabold" style={{ color: fg }}>Questions fréquentes</h2>
        </Reveal>
        <Accordion type="single" collapsible>
          {d.faq.map((f) => (
            <AccordionItem key={f.q} value={f.q}>
              <AccordionTrigger className="font-semibold" style={{ color: fg }}>{f.q}</AccordionTrigger>
              <AccordionContent style={{ color: sub }}>{f.a}</AccordionContent>
            </AccordionItem>
          ))}
        </Accordion>
      </section>
    );
  }

  if (d.slug === "medecin") {
    return (
      <section className="py-20 px-5 max-w-5xl mx-auto">
        <Reveal className="text-center mb-10">
          <h2 className="text-3xl md:text-4xl font-extrabold" style={{ color: fg }}>Nos praticiens</h2>
        </Reveal>
        <div className="grid md:grid-cols-3 gap-5">
          {d.doctors.map((doc, i) => (
            <Reveal key={doc.n} delay={i * 0.08}>
              <Card className="rounded-3xl text-center" style={{ background: cardBg, borderColor: border }}>
                <CardContent className="p-7">
                  <div className="w-20 h-20 rounded-full mx-auto flex items-center justify-center text-3xl" style={{ background: theme.accent + "22" }}>🧑‍⚕️</div>
                  <div className="font-bold mt-4" style={{ color: fg }}>{doc.n}</div>
                  <div className="text-sm mt-1" style={{ color: sub }}>{doc.s}</div>
                  <button className="mt-4 rounded-xl px-5 py-2 text-sm font-bold" style={{ background: theme.accent, color: "#fff" }}>RDV en ligne</button>
                </CardContent>
              </Card>
            </Reveal>
          ))}
        </div>
      </section>
    );
  }

  if (d.slug === "plombier") {
    return (
      <section id="sec-Urgence" className="py-20 px-5">
        <div className="max-w-4xl mx-auto rounded-3xl p-8 md:p-12 text-center border" style={{ background: "linear-gradient(135deg,#b91c1c,#ef4444)", borderColor: "#ef4444" }}>
          <motion.div animate={{ scale: [1, 1.08, 1] }} transition={{ repeat: Infinity, duration: 1.4 }} className="inline-block text-5xl">🚨</motion.div>
          <h2 className="text-3xl md:text-4xl font-extrabold mt-4 text-white">Urgence plomberie 24h/24 ?</h2>
          <p className="text-white/85 mt-3">Intervention en 45 min en moyenne, 7j/7, week-ends et jours fériés.</p>
          <a href="#resa" className="inline-flex items-center gap-2 mt-7 rounded-full bg-white text-red-700 font-extrabold px-8 py-4 text-lg hover:scale-105 transition shadow-xl">
            🚨 Demander une intervention urgente
          </a>
        </div>
        <div className="max-w-4xl mx-auto mt-8 flex flex-wrap justify-center gap-3">
          {d.badges.map((b) => (
            <span key={b} className="rounded-full border px-4 py-2 text-sm font-semibold"
              style={{ borderColor: theme.accent2, color: theme.accent2 }}>✓ {b}</span>
          ))}
        </div>
      </section>
    );
  }

  if (d.slug === "agence") {
    return (
      <section id="sec-Réalisations" className="py-20 px-5 max-w-6xl mx-auto">
        <Reveal className="text-center mb-10">
          <h2 className="text-3xl md:text-4xl font-extrabold" style={{ color: fg }}>Réalisations</h2>
        </Reveal>
        <div className="grid md:grid-cols-3 gap-5">
          {d.cases.map((c, i) => (
            <Reveal key={c.t} delay={i * 0.08}>
              <motion.div whileHover={{ y: -8, rotate: i % 2 ? 0.6 : -0.6 }} className="rounded-3xl overflow-hidden border" style={{ borderColor: border }}>
                <FakePhoto gradient={c.g} label={c.t} icon="🚀" h="h-48" />
                <div className="p-5" style={{ background: cardBg }}>
                  <div className="font-bold" style={{ color: fg }}>{c.t}</div>
                  <div className="font-extrabold mt-1" style={{ color: theme.accent }}>{c.m}</div>
                </div>
              </motion.div>
            </Reveal>
          ))}
        </div>
      </section>
    );
  }

  if (d.slug === "coiffeur") {
    return (
      <section id="sec-L'équipe" className="py-20 px-5 max-w-5xl mx-auto">
        <Reveal className="text-center mb-10">
          <h2 className="text-3xl md:text-4xl font-extrabold" style={{ color: fg }}>L'équipe</h2>
        </Reveal>
        <div className="grid sm:grid-cols-3 gap-5">
          {[["Léa", "Coiffeuse styliste", "👩‍🎨"], ["Marco", "Coloriste expert", "💇‍♂️"], ["Inès", "Spa & soins", "💆‍♀️"]].map(([n, r, e], i) => (
            <Reveal key={n} delay={i * 0.08}>
              <Card className="rounded-3xl text-center" style={{ background: cardBg, borderColor: border }}>
                <CardContent className="p-7">
                  <div className="w-20 h-20 rounded-full mx-auto flex items-center justify-center text-3xl" style={{ background: theme.accent + "22" }}>{e}</div>
                  <div className="font-bold mt-4 text-lg" style={{ color: fg }}>{n}</div>
                  <div className="text-sm" style={{ color: sub }}>{r}</div>
                  <button className="mt-4 rounded-xl px-5 py-2 text-sm font-bold" style={{ background: theme.accent, color: "#fff" }}>Réserver avec {n}</button>
                </CardContent>
              </Card>
            </Reveal>
          ))}
        </div>
      </section>
    );
  }
  return null;
}

function DemoPage({ dkey }) {
  const d = DEMOS[dkey];
  if (!d) return null;
  const theme = d.theme;
  const dark = theme.kind === "dark";
  const fg = dark ? "#fff" : "#1a1a1a";
  const sub = dark ? "rgba(255,255,255,.7)" : "rgba(0,0,0,.6)";
  const navigate = useNavigate();
  const heroRef = useRef(null);
  const { scrollY } = useScroll();
  const yBg = useTransform(scrollY, [0, 500], [0, 120]);

  useEffect(() => { window.scrollTo(0, 0); }, [dkey]);

  return (
    <div className="min-h-screen overflow-x-hidden" style={{ background: theme.bg, color: fg }}>
      <DemoNav d={d} theme={theme} onBack={() => navigate("/")} />

      {/* HERO avec photo illustrative du métier */}
      <section className="relative">
        <motion.div ref={heroRef} style={{ y: yBg, background: d.heroImg }} className="absolute inset-0" />
        <motion.img
          src={PHOTOS[dkey]}
          srcSet={srcSetUnsplash(PHOTOS[dkey])}
          sizes="100vw"
          width={1400}
          height={900}
          alt={d.metier}
          initial={{ scale: 1.15 }}
          animate={{ scale: 1 }}
          transition={{ duration: 2.2, ease: "easeOut" }}
          style={{ y: yBg }}
          className="absolute inset-0 w-full h-full object-cover"
          onError={(e) => { (e.currentTarget as HTMLImageElement).style.display = "none"; }}
        />
        <div className="absolute inset-0" style={{ background: dark ? "linear-gradient(180deg, rgba(0,0,0,.35), rgba(0,0,0,.65))" : "linear-gradient(180deg, rgba(0,0,0,.15), rgba(0,0,0,.45))" }} />
        <div className="relative max-w-6xl mx-auto px-5 pt-24 pb-28 text-center">
          <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 0.7 }}>
            <div className="text-6xl md:text-7xl mb-6 drop-shadow-xl">{d.emoji}</div>
            <h1 className="text-4xl md:text-6xl font-extrabold tracking-tight leading-tight drop-shadow">{d.brand}</h1>
            <p className="mt-5 text-lg md:text-2xl max-w-2xl mx-auto drop-shadow" style={{ color: dark ? "rgba(255,255,255,.9)" : "#fff" }}>{d.tagline}</p>
            <div className="mt-9 flex flex-wrap justify-center gap-4">
              <a href="#resa">
                <motion.button whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.97 }}
                  className="rounded-full font-extrabold text-base px-8 py-4 shadow-2xl"
                  style={{ background: theme.accent, color: dark ? "#0b0b0e" : "#fff" }}>
                  {d.cta.primary} →
                </motion.button>
              </a>
              <motion.button whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.97 }}
                className="rounded-full font-bold text-base px-8 py-4 backdrop-blur border"
                style={{ background: "rgba(255,255,255,.12)", color: "#fff", borderColor: "rgba(255,255,255,.35)" }}>
                {d.cta.secondary}
              </motion.button>
            </div>
          </motion.div>
        </div>
      </section>

      {/* STATS */}
      <section className="max-w-6xl mx-auto px-5 -mt-12 relative z-10">
        <div className="grid grid-cols-3 gap-3 md:gap-5">
          {(d.statsFix || d.stats).map(([a, b], i) => (
            <Reveal key={b} delay={i * 0.08}>
              <Card className="rounded-2xl text-center border shadow-xl" style={{ background: dark ? "rgba(255,255,255,.06)" : "#fff", borderColor: dark ? "rgba(255,255,255,.1)" : "rgba(0,0,0,.08)" }}>
                <CardContent className="py-5 px-3">
                  <div className="text-xl md:text-3xl font-extrabold" style={{ color: theme.accent }}>{a}</div>
                  <div className="text-[11px] md:text-sm mt-1" style={{ color: sub }}>{b}</div>
                </CardContent>
              </Card>
            </Reveal>
          ))}
        </div>
      </section>

      {/* SERVICES */}
      <section id="sec-Services" className="max-w-6xl mx-auto px-5 py-20">
        <Reveal className="text-center mb-12">
          <h2 className="text-3xl md:text-5xl font-extrabold">Nos services</h2>
          <p className="mt-4 max-w-xl mx-auto" style={{ color: sub }}>{d.tagline}</p>
        </Reveal>
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {d.services.map((s, i) => (
            <Reveal key={s.t} delay={i * 0.07}>
              <motion.div whileHover={{ y: -8 }} className="rounded-3xl border p-6 h-full transition-shadow hover:shadow-2xl"
                style={{ background: dark ? "rgba(255,255,255,.05)" : "#fff", borderColor: dark ? "rgba(255,255,255,.1)" : "rgba(0,0,0,.08)" }}>
                <div className="w-12 h-12 rounded-2xl flex items-center justify-center text-2xl" style={{ background: theme.accent + "22" }}>
                  {["✨", "🎨", "🛠️", "📞"][i % 4]}
                </div>
                <div className="font-bold mt-4 text-lg">{s.t}</div>
                <div className="text-sm mt-2" style={{ color: sub }}>{s.d}</div>
              </motion.div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* GALERIE */}
      <section className="max-w-6xl mx-auto px-5 pb-20">
        <Reveal className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            { g: d.heroImg, img: PHOTOS[dkey] },
            { g: "linear-gradient(135deg,#e0c3a0,#b5895a)", img: PHOTOS[dkey] },
            { g: "linear-gradient(135deg,#a8c8e8,#5a7fa8)" },
            { g: "linear-gradient(135deg,#e8b8c8,#a85a78)" },
          ].map(({ g, img }, i) => (
            <motion.div key={i} whileHover={{ scale: 1.05 }} transition={{ type: "spring", stiffness: 200 }}>
              <FakePhoto gradient={g} img={img ? img + "&sat=-40" : null} label="Galerie" icon={d.emoji} h="h-40 md:h-52" />
            </motion.div>
          ))}
        </Reveal>
      </section>

      <SignatureModule d={d} theme={theme} />

      {/* AVIS */}
      <section id="sec-Avis" className="py-20 px-5" style={{ background: dark ? "rgba(255,255,255,.03)" : "rgba(0,0,0,.02)" }}>
        <div className="max-w-6xl mx-auto">
          <Reveal className="text-center mb-12">
            <h2 className="text-3xl md:text-5xl font-extrabold">Ils nous font confiance</h2>
          </Reveal>
          <div className="grid md:grid-cols-3 gap-5">
            {d.reviews.map((r, i) => (
              <Reveal key={r.n} delay={i * 0.08}>
                <Card className="rounded-3xl h-full" style={{ background: dark ? "rgba(255,255,255,.05)" : "#fff", borderColor: dark ? "rgba(255,255,255,.1)" : "rgba(0,0,0,.08)" }}>
                  <CardContent className="p-6">
                    <Stars n={r.r} color={theme.accent} />
                    <div className="mt-3 text-sm leading-relaxed" style={{ color: sub }}>« {r.t} »</div>
                    <div className="mt-4 font-bold text-sm">{r.n}</div>
                  </CardContent>
                </Card>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      <BookingModule d={d} theme={theme} />

      {/* FOOTER */}
      <footer className="border-t px-5 py-12" style={{ borderColor: dark ? "rgba(255,255,255,.08)" : "rgba(0,0,0,.08)" }}>
        <div className="max-w-6xl mx-auto flex flex-col md:flex-row items-center justify-between gap-6">
          <div className="flex items-center gap-2.5">
            <span className="text-2xl">{d.emoji}</span>
            <div>
              <div className="font-extrabold">{d.brand}</div>
              <div className="text-xs" style={{ color: sub }}>{d.hours}</div>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <span className="text-xs" style={{ color: sub }}>Site démo conçu par</span>
            <ABLogo size={30} mono light={dark} />
          </div>
        </div>
      </footer>

      <StickyConversionBar d={d} theme={theme} onBack={() => navigate("/")} />
    </div>
  );
}

/* ============================================================
   APP — ROUTAGE
   ============================================================ */
function ScrollToTop() {
  const { pathname } = useLocation();
  useEffect(() => { window.scrollTo(0, 0); }, [pathname]);
  // Ancres internes (#demos, #contact…) : avec HashRouter, le hash porte
  // la route (#/demo/plombier). On intercepte les ancres simples pour
  // défiler vers la section sans changer de route.
  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      const lien = (e.target as HTMLElement).closest?.('a[href^="#"]');
      if (!lien) return;
      const href = lien.getAttribute("href") || "";
      if (href.length < 2 || href.startsWith("#/")) return;
      const cible = document.getElementById(decodeURIComponent(href.slice(1)));
      if (cible) {
        e.preventDefault();
        cible.scrollIntoView({ behavior: "smooth" });
      }
    };
    document.addEventListener("click", onClick);
    return () => document.removeEventListener("click", onClick);
  }, []);
  return null;
}

function NotFound() {
  return (
    <main className="min-h-screen bg-slate-950 text-white flex items-center justify-center px-5">
      <div className="max-w-xl text-center">
        <div className="text-7xl font-black mb-4">404</div>
        <h1 className="text-2xl font-extrabold mb-3">Page introuvable</h1>
        <p className="text-slate-400 mb-8">
          Cette adresse ne correspond à aucune démo. Choisissez un métier
          ci-dessous ou revenez à l'accueil.
        </p>
        <div className="flex flex-wrap justify-center gap-2 mb-8">
          {ORDER.map((k) => (
            <Link key={k} to={`/demo/${k}`}
              className="px-4 py-2 rounded-full border border-slate-700 hover:border-emerald-400 hover:text-emerald-300 text-sm font-semibold transition">
              {DEMOS[k].emoji} {DEMOS[k].metier}
            </Link>
          ))}
        </div>
        <Link to="/">
          <Button className="rounded-full bg-gradient-to-r from-[#35d07f] to-[#2f9be0] text-slate-950 font-bold hover:opacity-90">
            Retour à l'accueil
          </Button>
        </Link>
      </div>
    </main>
  );
}

export default function App() {
  return (
    <HashRouter>
      <ScrollToTop />
      <Routes>
        <Route path="/" element={<Home />} />
        {ORDER.map((k) => (
          <Route key={k} path={`/demo/${k}`} element={<DemoPage dkey={k} />} />
        ))}
        <Route path="*" element={<NotFound />} />
      </Routes>
    </HashRouter>
  );
}