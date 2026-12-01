import React from "react";
import { Audio, Series, staticFile } from "remotion";
import stats from "../data/stats.json";
import settings from "../data/settings.json";
import { Accent, color, From, Heading, montserrat, Scene, Text } from "./brand";

const MONTHS = [
  "tammikuu", "helmikuu", "maaliskuu", "huhtikuu", "toukokuu", "kesäkuu",
  "heinäkuu", "elokuu", "syyskuu", "lokakuu", "marraskuu", "joulukuu",
];

const year = stats.meta.year;

/** Titles come from organisers: drop emojis and soften all-capitals. */
const tidy = (title: string) => {
  const plain = title.replace(/[\p{Extended_Pictographic}️]/gu, "").replace(/\s+/g, " ").trim();
  if (plain === plain.toUpperCase()) return plain.charAt(0) + plain.slice(1).toLowerCase();
  return plain.replace(/\p{Lu}{5,}/gu, (word) => word.charAt(0) + word.slice(1).toLowerCase());
};

const shortDate = (iso: string) => {
  const [, month, day] = iso.split("-").map(Number);
  return `${day}.${month}.`;
};

const row: React.CSSProperties = {
  display: "flex", justifyContent: "space-between", fontSize: 48,
  padding: "22px 0", borderBottom: "2px solid rgba(255,255,255,0.3)",
};

const Intro = () => (
  <Scene>
    <Heading size={104}>
      Millainen oli
      <br />
      vuosi <Accent>{year}</Accent>?
    </Heading>
  </Scene>
);

const Totals = () => (
  <Scene>
    <Heading>
      Meille ilmoitettiin <Accent>{stats.totals.demonstrations}</Accent> mielenosoitusta.
    </Heading>
    <From at={45}>
      <Text>Niitä oli {stats.totals.cities} paikkakunnalla.</Text>
    </From>
  </Scene>
);

const Cities = () => {
  const shown = stats.top_cities.slice(0, 5);
  const rest = stats.totals.demonstrations - shown.reduce((sum, city) => sum + city.count, 0);
  return (
    <Scene>
      <Heading size={68}>Missä?</Heading>
      <div style={{ marginTop: 30 }}>
        {shown.map((city, index) => (
          <div key={city.city} style={{ ...row, fontWeight: index === 0 ? 700 : 400 }}>
            <span>{city.city}</span>
            <span>{city.count}</span>
          </div>
        ))}
        <div style={row}>
          <span>Muut paikkakunnat</span>
          <span>{rest}</span>
        </div>
      </div>
    </Scene>
  );
};

const Months = () => {
  const best = Math.max(...stats.months);
  const top = Number(stats.top_month.month.slice(5, 7)) - 1;
  return (
    <Scene>
      <Heading size={68}>Milloin?</Heading>
      <div style={{ display: "flex", alignItems: "flex-end", gap: 14, height: 520, marginTop: 50 }}>
        {stats.months.map((count, index) => (
          <div key={index} style={{ flex: 1, textAlign: "center" }}>
            <div style={{ fontSize: 28, marginBottom: 8 }}>{count}</div>
            <div style={{ height: (count / best) * 420, background: index === top ? color.orange : color.white }} />
            <div style={{ fontSize: 28, marginTop: 10 }}>{index + 1}</div>
          </div>
        ))}
      </div>
      <Text>Eniten oli {MONTHS[top].replace("kuu", "kuussa")}.</Text>
    </Scene>
  );
};

const MostViewed = () => {
  const seen = new Set<string>();
  const demos = stats.top_demos_by_views.filter((demo) => {
    const key = tidy(demo.title).toLowerCase();
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  }).slice(0, 5);
  return (
    <Scene crowd={false}>
      <Heading size={68}>Näitä katsottiin sivustolla eniten</Heading>
      <div style={{ marginTop: 40 }}>
        {demos.map((demo, index) => (
          <From key={demo.title + demo.date} at={index * 20}>
            <div style={{ padding: "26px 0", borderBottom: "2px solid rgba(255,255,255,0.3)" }}>
              <div style={{ fontFamily: montserrat, fontWeight: 700, fontSize: 46, lineHeight: 1.25,
                color: index === 0 ? color.orange : color.white }}>
                {tidy(demo.title)}
              </div>
              <div style={{ fontSize: 36, marginTop: 10 }}>
                {demo.city} {shortDate(demo.date)}, {demo.views.toLocaleString("fi-FI")} katselua
              </div>
            </div>
          </From>
        ))}
      </div>
    </Scene>
  );
};

const Organisers = () => {
  const top = stats.top_organizations.by_demo_count;
  const names = top.name.split(" & ");
  return (
    <Scene>
      <Heading size={68}>Kuka järjesti eniten?</Heading>
      <div style={{ marginTop: 40 }}>
        {names.map((name) => (
          <div key={name} style={row}>
            <span>{name}</span>
            <span>{top.count}</span>
          </div>
        ))}
      </div>
    </Scene>
  );
};

const Fundraiser = () => {
  const f = settings.fundraiser;
  return (
    <Scene footer={<div style={{ fontSize: 28, lineHeight: 1.5 }}>{f.legal.map((line) => <div key={line}>{line}</div>)}</div>}>
      <Heading>Pienkeräys on auki {f.openUntil} asti.</Heading>
      <Text>Keräämme rahaa tarroihin, julisteisiin ja banderolleihin.</Text>
      <Text><Accent><b>{f.url}</b></Accent></Text>
    </Scene>
  );
};

const Thanks = () => (
  <Scene>
    <Heading>Palvelua pyörittävät vapaaehtoiset.</Heading>
    <Text>Kiitos, kun järjestit, osallistuit tai kerroit meille tapahtumasta.</Text>
    <From at={60}>
      <div style={{ marginTop: 70 }}>
        <Heading><Accent>Hyvää uutta vuotta!</Accent></Heading>
      </div>
    </From>
  </Scene>
);

/** Durations in frames at 30 fps. */
const SCENES: [React.FC, number][] = [
  [Intro, 75],
  [Totals, 135],
  [Cities, 165],
  [Months, 150],
  [MostViewed, 240],
  [Organisers, 120],
  ...(settings.fundraiser.show ? ([[Fundraiser, 150]] as [React.FC, number][]) : []),
  [Thanks, 165],
];

export const TOTAL_FRAMES = SCENES.reduce((sum, [, frames]) => sum + frames, 0);

export const Wrapped: React.FC = () => (
  <>
  {/* Original drum track from scripts/sound.py; scene changes fall on its beats. */}
  <Audio src={staticFile("beat.wav")} />
  <Series>
    {SCENES.map(([Component, frames], index) => (
      <Series.Sequence key={index} durationInFrames={frames}>
        <Component />
      </Series.Sequence>
    ))}
  </Series>
  </>
);
