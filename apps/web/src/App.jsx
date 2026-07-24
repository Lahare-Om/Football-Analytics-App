import { useEffect, useMemo, useState } from "react"
import { motion } from "framer-motion"
import { Activity, Bell, BrainCircuit, CalendarDays, ChartNoAxesCombined, ChevronRight, CircleDot, Flame, Newspaper, Radio, Search, Shield, Sparkles, Star, Swords, Trophy, UserRound, UsersRound } from "lucide-react"
import { Area, Bar, BarChart, CartesianGrid, ComposedChart, Line, PolarAngleAxis, PolarGrid, Radar, RadarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts"
import { usePlatformStore } from "./store"

const nav = [
  { id: "home", label: "Today", icon: Radio },
  { id: "matches", label: "Matches", icon: CalendarDays },
  { id: "competitions", label: "Competitions", icon: Trophy },
  { id: "clubs", label: "Clubs", icon: Shield },
  { id: "players", label: "Players", icon: UserRound },
  { id: "tactical", label: "Tactical", icon: Swords },
  { id: "news", label: "News", icon: Newspaper },
  { id: "fantasy", label: "Fantasy", icon: Sparkles },
]

function App() {
  const data = usePlatformStore()
  const [section, setSection] = useState("home")
  const [query, setQuery] = useState("")
  const [selectedClub, setSelectedClub] = useState("ars")
  const [selectedPlayer, setSelectedPlayer] = useState("saka")
  const [selectedCompetition, setSelectedCompetition] = useState("premier-league")

  useEffect(() => {
    data.loadDashboard()
  }, [data.loadDashboard])

  useEffect(() => {
    const socket = data.connectLiveFeed()
    return () => socket.close()
  }, [data.connectLiveFeed])

  const club = data.clubs.find((item) => item.id === selectedClub) ?? data.clubs[0]
  const player = data.players.find((item) => item.id === selectedPlayer) ?? data.players[0]
  const competition = data.competitions.find((item) => item.id === selectedCompetition) ?? data.competitions[0]
  const filtered = useMemo(() => {
    const text = query.toLowerCase()
    if (!text) return { clubs: data.clubs, players: data.players, competitions: data.competitions }
    return {
      clubs: data.clubs.filter((item) => `${item.name} ${item.league}`.toLowerCase().includes(text)),
      players: data.players.filter((item) => `${item.name} ${item.club}`.toLowerCase().includes(text)),
      competitions: data.competitions.filter((item) => item.name.toLowerCase().includes(text)),
    }
  }, [data.clubs, data.competitions, data.players, query])

  if (data.isLoading || !data.activeMatch) {
    return <div className="grid min-h-screen place-items-center bg-pitch text-signal">Loading football universe...</div>
  }

  return (
    <main className="min-h-screen bg-pitch text-slate-100">
      <aside className="fixed inset-y-0 left-0 z-20 hidden w-64 border-r border-white/10 bg-[#09110f]/95 p-4 xl:block">
        <Brand />
        <div className="mt-8 space-y-1">
          {nav.map((item) => <NavButton key={item.id} item={item} active={section === item.id} onClick={() => setSection(item.id)} />)}
        </div>
      </aside>

      <div className="xl:pl-64">
        <header className="sticky top-0 z-10 border-b border-white/10 bg-pitch/90 backdrop-blur">
          <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-4">
            <Brand compact />
            <div className="flex min-w-[260px] flex-1 items-center gap-2 rounded border border-white/10 bg-white/5 px-3 py-2 md:max-w-xl">
              <Search size={17} className="text-slate-400" />
              <input value={query} onChange={(event) => setQuery(event.target.value)} className="w-full bg-transparent text-sm outline-none placeholder:text-slate-500" placeholder="Search clubs, players, competitions" />
            </div>
            <button className="grid h-10 w-10 place-items-center rounded border border-white/10 bg-white/5" title="Notifications">
              <Bell size={18} />
            </button>
          </div>
          <div className="flex gap-2 overflow-x-auto px-4 pb-3 xl:hidden">
            {nav.map((item) => <button key={item.id} onClick={() => setSection(item.id)} className={`shrink-0 rounded px-3 py-2 text-sm ${section === item.id ? "bg-signal text-pitch" : "bg-white/5 text-slate-300"}`}>{item.label}</button>)}
          </div>
          {data.dataStatus && (
            <div className={`border-t border-white/10 px-4 py-2 text-center text-xs font-bold ${data.dataStatus.mode === "live-provider" ? "bg-signal text-pitch" : "bg-amber-400 text-black"}`}>
              {data.dataStatus.mode === "live-provider" ? "LIVE PROVIDER DATA" : "SAMPLE DATA - add API_FOOTBALL_KEY for real-time football feeds"}
            </div>
          )}
        </header>

        <div className="mx-auto max-w-7xl px-4 py-5">
          {query && <SearchResults results={filtered} setSection={setSection} setSelectedClub={setSelectedClub} setSelectedCompetition={setSelectedCompetition} setSelectedPlayer={setSelectedPlayer} />}
          {!query && section === "home" && <Home data={data} setSection={setSection} />}
          {!query && section === "matches" && <Matches data={data} />}
          {!query && section === "competitions" && <Competitions competitions={data.competitions} selected={competition} onSelect={setSelectedCompetition} />}
          {!query && section === "clubs" && <Clubs clubs={data.clubs} selected={club} onSelect={setSelectedClub} />}
          {!query && section === "players" && <Players players={data.players} selected={player} onSelect={setSelectedPlayer} />}
          {!query && section === "tactical" && <Tactical tactical={data.tactical} />}
          {!query && section === "news" && <News news={data.news} />}
          {!query && section === "fantasy" && <Fantasy picks={data.fantasy} />}
        </div>
      </div>
    </main>
  )
}

function Brand({ compact = false }) {
  return (
    <div className={`flex items-center gap-3 ${compact ? "xl:hidden" : ""}`}>
      <div className="grid h-10 w-10 place-items-center rounded bg-signal text-pitch"><ChartNoAxesCombined size={22} /></div>
      <div>
        <p className="text-xs font-semibold uppercase tracking-widest text-signal">Football IQ</p>
        <h1 className="text-lg font-black">Analytics Platform</h1>
      </div>
    </div>
  )
}

function NavButton({ item, active, onClick }) {
  const Icon = item.icon
  return (
    <button onClick={onClick} className={`flex w-full items-center gap-3 rounded px-3 py-3 text-sm font-semibold ${active ? "bg-signal text-pitch" : "text-slate-300 hover:bg-white/5"}`}>
      <Icon size={18} />
      {item.label}
    </button>
  )
}

function Home({ data, setSection }) {
  return (
    <div className="grid gap-4">
      <section className="stadium-bg overflow-hidden rounded border border-white/10 p-4 md:p-6">
        <div className="grid gap-4 lg:grid-cols-[1.35fr_0.65fr]">
          <LiveMatchCard match={data.activeMatch} pulse={data.livePulse} />
          <PredictionCard prediction={data.predictions[0]} />
        </div>
      </section>
      <div className="grid gap-4 lg:grid-cols-3">
        <MiniCollection title="Top Competitions" icon={<Trophy size={18} />} items={data.competitions.map((item) => `${item.name} - ${item.country}`)} onMore={() => setSection("competitions")} />
        <MiniCollection title="Featured Clubs" icon={<Shield size={18} />} items={data.clubs.map((item) => `${item.name} - ${item.rating}`)} onMore={() => setSection("clubs")} />
        <MiniCollection title="Elite Players" icon={<UserRound size={18} />} items={data.players.map((item) => `${item.name} - ${item.stats.goals}G`)} onMore={() => setSection("players")} />
      </div>
      <div className="grid gap-4 lg:grid-cols-[1.2fr_0.8fr]">
        <Matches data={data} compact />
        <News news={data.news} compact />
      </div>
    </div>
  )
}

function LiveMatchCard({ match, pulse }) {
  return (
    <motion.article initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="rounded border border-white/10 bg-black/55 p-5 shadow-glow backdrop-blur">
      <div className="mb-4 flex items-center justify-between">
        <span className="flex items-center gap-2 text-sm text-slate-300"><Radio size={17} className="text-signal" />{match.league}</span>
        <span className="rounded bg-red-500/20 px-2 py-1 text-xs font-bold text-red-200">{match.status} {match.minute}'</span>
      </div>
      <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-3">
        <Team team={match.home} />
        <div className="text-center text-5xl font-black tabular-nums md:text-7xl">{match.home_score}<span className="mx-3 text-slate-500">:</span>{match.away_score}</div>
        <Team team={match.away} right />
      </div>
      <p className="mt-3 text-center text-sm text-slate-400">{match.venue}</p>
      <div className="mt-5 h-3 overflow-hidden rounded bg-white/10"><div className="h-full bg-signal" style={{ width: `${match.stats.possession_home}%` }} /></div>
      <div className="mt-2 flex justify-between text-xs text-slate-300"><span>{match.stats.possession_home}% possession</span><span>{match.stats.possession_away}%</span></div>
      {pulse && <div className="mt-4 rounded border border-signal/25 bg-signal/10 px-3 py-2 text-sm text-signal">{pulse.label} - {pulse.intensity}% pressure</div>}
    </motion.article>
  )
}

function Team({ team, right = false }) {
  return (
    <div className={`flex items-center gap-3 ${right ? "flex-row-reverse text-right" : ""}`}>
      <Logo value={team.logo} fallback={team.short_name} color={team.color} />
      <div><p className="font-black">{team.short_name}</p><p className="hidden text-xs text-slate-400 sm:block">{team.name}</p></div>
    </div>
  )
}

function Logo({ value, fallback, color = "#35f48b" }) {
  const isImage = typeof value === "string" && value.startsWith("http")
  return (
    <div className="grid h-12 w-12 place-items-center rounded bg-white p-1 font-black text-pitch">
      {isImage ? <img src={value} alt="" className="h-full w-full object-contain" /> : <span className="grid h-full w-full place-items-center rounded" style={{ background: color }}>{value || fallback?.slice(0, 3)}</span>}
    </div>
  )
}

function PredictionCard({ prediction }) {
  if (!prediction) return null
  return (
    <Panel title="AI Prediction" icon={<BrainCircuit size={18} />}>
      <p className="text-3xl font-black text-signal">{prediction.projected_score}</p>
      <p className="mt-2 text-sm leading-6 text-slate-300">{prediction.headline}</p>
      {["home_win", "draw", "away_win"].map((key) => <Meter key={key} label={key.replace("_", " ")} value={prediction[key]} />)}
    </Panel>
  )
}

function Matches({ data, compact = false }) {
  return (
    <Panel title="Match Center" icon={<Radio size={18} />}>
      <div className={`grid gap-3 ${compact ? "" : "lg:grid-cols-[0.8fr_1.2fr]"}`}>
        <div className="space-y-3">
          {data.liveMatches.map((match) => <MatchRow key={match.id} match={match} />)}
        </div>
        {!compact && <MatchDetail match={data.activeMatch} />}
      </div>
    </Panel>
  )
}

function MatchRow({ match }) {
  return (
    <div className="rounded border border-white/10 bg-white/[0.03] p-3">
      <div className="mb-2 flex justify-between text-xs text-slate-400"><span>{match.league}</span><span>{match.status} {match.minute}'</span></div>
      <div className="flex items-center justify-between font-semibold"><span>{match.home.name}</span><span className="text-xl tabular-nums">{match.home_score} - {match.away_score}</span><span>{match.away.name}</span></div>
    </div>
  )
}

function MatchDetail({ match }) {
  const stats = [
    { label: "xG", home: match.stats.xg_home, away: match.stats.xg_away },
    { label: "Shots", home: match.stats.shots_home, away: match.stats.shots_away },
    { label: "Pass %", home: match.stats.pass_accuracy_home, away: match.stats.pass_accuracy_away },
    { label: "Corners", home: match.stats.corners_home, away: match.stats.corners_away },
  ]
  return (
    <div>
      <div className="h-56">
        <ResponsiveContainer width="100%" height="100%"><BarChart data={stats}><CartesianGrid stroke="#20332c" vertical={false} /><XAxis dataKey="label" stroke="#94a3b8" /><YAxis stroke="#94a3b8" /><Tooltip contentStyle={tooltip} /><Bar dataKey="home" fill="#35f48b" radius={[4, 4, 0, 0]} /><Bar dataKey="away" fill="#38d5ff" radius={[4, 4, 0, 0]} /></BarChart></ResponsiveContainer>
      </div>
      <div className="mt-3 grid gap-2 sm:grid-cols-2">{match.timeline.map((event) => <div key={`${event.minute}-${event.player}`} className="rounded bg-white/[0.03] px-3 py-2 text-sm"><span className="font-bold text-signal">{event.minute}'</span> {event.label} <b>{event.player}</b></div>)}</div>
    </div>
  )
}

function Competitions({ competitions, selected, onSelect }) {
  return (
    <DirectoryLayout list={competitions} selectedId={selected?.id} onSelect={onSelect} label={(item) => item.name}>
      <Hero title={selected.name} meta={`${selected.country} - ${selected.season}`} value={`${selected.clubs} clubs`} icon={<Trophy />} />
      <div className="grid gap-4 lg:grid-cols-[1.2fr_0.8fr]">
        <Table rows={selected.standings} />
        <Panel title="Leaders" icon={<Flame size={18} />}>{Object.entries(selected.leaders).map(([key, value]) => <Metric key={key} label={key.replace("_", " ")} value={value} />)}</Panel>
      </div>
    </DirectoryLayout>
  )
}

function Clubs({ clubs, selected, onSelect }) {
  const radar = Object.entries(selected.metrics).filter(([, value]) => value <= 100).map(([metric, value]) => ({ metric, value }))
  return (
    <DirectoryLayout list={clubs} selectedId={selected.id} onSelect={onSelect} label={(item) => item.name}>
      <Hero title={selected.name} meta={`${selected.league} - ${selected.stadium}`} value={`Rating ${selected.rating}`} icon={<Shield />} />
      <div className="grid gap-4 lg:grid-cols-[0.9fr_1.1fr]">
        <Panel title="Club Profile" icon={<UsersRound size={18} />}><Metric label="Manager" value={selected.manager} /><Metric label="Founded" value={selected.founded} /><Metric label="Position" value={`#${selected.position}`} /><div className="mt-3 flex gap-2">{selected.form.map((item, index) => <Form key={index} value={item} />)}</div></Panel>
        <Panel title="Squad" icon={<UserRound size={18} />}><div className="grid gap-2">{selected.squad.map((p) => <div key={p.name} className="grid grid-cols-[1fr_42px_48px_80px] rounded bg-white/[0.03] px-3 py-2 text-sm"><span>{p.name}</span><span>{p.role}</span><span>{p.rating}</span><span>{p.value}</span></div>)}</div></Panel>
      </div>
      <Panel title="Team Radar" icon={<Activity size={18} />}><ChartRadar data={radar} /></Panel>
    </DirectoryLayout>
  )
}

function Players({ players, selected, onSelect }) {
  return (
    <DirectoryLayout list={players} selectedId={selected.id} onSelect={onSelect} label={(item) => item.name}>
      <Hero title={selected.name} meta={`${selected.club} - ${selected.role}`} value={selected.market_value} icon={<UserRound />} />
      <div className="grid gap-4 lg:grid-cols-[0.75fr_1.25fr]">
        <Panel title="Season Stats" icon={<Activity size={18} />}>{Object.entries(selected.stats).map(([key, value]) => <Metric key={key} label={key} value={value} />)}</Panel>
        <Panel title="Goal Contribution Trend" icon={<ChartNoAxesCombined size={18} />}><Trend data={selected.trend} /></Panel>
      </div>
      <Compare players={players} selected={selected} />
    </DirectoryLayout>
  )
}

function Tactical({ tactical }) {
  return (
    <div className="grid gap-4 lg:grid-cols-[1.1fr_0.9fr]">
      <Panel title="Formation Map" icon={<Swords size={18} />}><div className="relative aspect-[7/5] rounded border border-signal/30 bg-[linear-gradient(90deg,rgba(53,244,139,.08)_1px,transparent_1px),linear-gradient(rgba(53,244,139,.08)_1px,transparent_1px)] bg-[size:20%_20%]">{tactical.formation.map((p, i) => <div key={`${p.name}-${i}`} className="absolute grid h-10 w-10 -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full bg-signal text-xs font-black text-pitch" style={{ left: `${p.x}%`, top: `${p.y}%` }}>{p.name}</div>)}</div></Panel>
      <Panel title="Shot Zones" icon={<CircleDot size={18} />}><div className="h-72"><ResponsiveContainer width="100%" height="100%"><BarChart data={tactical.shot_zones}><CartesianGrid stroke="#20332c" vertical={false} /><XAxis dataKey="zone" stroke="#94a3b8" /><YAxis stroke="#94a3b8" /><Tooltip contentStyle={tooltip} /><Bar dataKey="xg" fill="#35f48b" radius={[4, 4, 0, 0]} /></BarChart></ResponsiveContainer></div></Panel>
      <Panel title="Passing Network" icon={<Activity size={18} />}><div className="grid gap-2">{tactical.passing_network.map((item) => <Meter key={`${item.from}-${item.to}`} label={`${item.from} to ${item.to}`} value={item.volume} />)}</div></Panel>
    </div>
  )
}

function News({ news, compact = false }) {
  return <Panel title="News and Transfers" icon={<Newspaper size={18} />}><div className={`grid gap-3 ${compact ? "" : "md:grid-cols-2"}`}>{news.map((item) => <article key={item.id} className="rounded border border-white/10 bg-white/[0.03] p-4"><p className="text-xs font-bold uppercase text-cyan">{item.type} - {item.club}</p><h3 className="mt-2 font-bold">{item.title}</h3><p className="mt-3 text-sm text-slate-400">{item.source} - {item.time}</p></article>)}</div></Panel>
}

function Fantasy({ picks }) {
  return <Panel title="Fantasy Assistant" icon={<Sparkles size={18} />}><div className="grid gap-3 md:grid-cols-2">{picks.map((pick) => <div key={pick.player} className="rounded border border-white/10 bg-white/[0.03] p-4"><div className="flex items-start justify-between"><div><h3 className="font-black">{pick.player}</h3><p className="text-sm text-slate-400">{pick.club} vs {pick.fixture}</p></div><p className="text-2xl font-black text-signal">{pick.captain_score}</p></div><Meter label={`Risk ${pick.risk}`} value={pick.captain_score} /><p className="text-sm text-slate-300">Price {pick.price}</p></div>)}</div></Panel>
}

function SearchResults({ results, setSection, setSelectedClub, setSelectedCompetition, setSelectedPlayer }) {
  return (
    <div className="grid gap-4 lg:grid-cols-3">
      <ResultColumn title="Clubs" items={results.clubs} label={(item) => item.name} onClick={(item) => { setSelectedClub(item.id); setSection("clubs") }} />
      <ResultColumn title="Players" items={results.players} label={(item) => item.name} onClick={(item) => { setSelectedPlayer(item.id); setSection("players") }} />
      <ResultColumn title="Competitions" items={results.competitions} label={(item) => item.name} onClick={(item) => { setSelectedCompetition(item.id); setSection("competitions") }} />
    </div>
  )
}

function DirectoryLayout({ list, selectedId, onSelect, label, children }) {
  return (
    <div className="grid gap-4 lg:grid-cols-[280px_1fr]">
      <Panel title="Directory" icon={<Search size={18} />}><div className="space-y-2">{list.map((item) => <button key={item.id} onClick={() => onSelect(item.id)} className={`flex w-full items-center justify-between rounded px-3 py-3 text-left text-sm ${selectedId === item.id ? "bg-signal text-pitch" : "bg-white/[0.03] text-slate-200"}`}><span className="font-bold">{label(item)}</span><ChevronRight size={16} /></button>)}</div></Panel>
      <div className="grid gap-4">{children}</div>
    </div>
  )
}

function ResultColumn({ title, items, label, onClick }) {
  return <Panel title={title} icon={<Search size={18} />}><div className="space-y-2">{items.map((item) => <button key={item.id} onClick={() => onClick(item)} className="flex w-full justify-between rounded bg-white/[0.03] px-3 py-3 text-left text-sm font-bold">{label(item)}<ChevronRight size={16} /></button>)}</div></Panel>
}

function MiniCollection({ title, icon, items, onMore }) {
  return <Panel title={title} icon={icon}>{items.slice(0, 4).map((item) => <p key={item} className="border-b border-white/10 py-2 text-sm text-slate-300">{item}</p>)}<button onClick={onMore} className="mt-3 text-sm font-bold text-signal">View all</button></Panel>
}

function Hero({ title, meta, value, icon }) {
  return <section className="rounded border border-white/10 bg-white/[0.04] p-5"><div className="flex flex-wrap items-center justify-between gap-4"><div><p className="text-sm uppercase tracking-widest text-signal">{meta}</p><h2 className="mt-1 text-4xl font-black">{title}</h2></div><div className="flex items-center gap-3 rounded bg-signal px-4 py-3 font-black text-pitch">{icon}{value}</div></div></section>
}

function Panel({ title, icon, children }) {
  return <article className="rounded border border-white/10 bg-panel/80 p-4"><div className="mb-4 flex items-center gap-2"><span className="text-signal">{icon}</span><h2 className="text-lg font-bold">{title}</h2></div>{children}</article>
}

function Metric({ label, value }) {
  return <div className="flex justify-between border-b border-white/10 py-2 text-sm"><span className="capitalize text-slate-400">{label}</span><b>{value}</b></div>
}

function Meter({ label, value }) {
  return <div className="mt-3"><div className="mb-1 flex justify-between text-sm"><span className="capitalize text-slate-300">{label}</span><b>{value}%</b></div><div className="h-2 rounded bg-white/10"><div className="h-full rounded bg-signal" style={{ width: `${Math.min(value, 100)}%` }} /></div></div>
}

function Form({ value }) {
  return <span className={`grid h-8 w-8 place-items-center rounded text-sm font-black ${value === "W" ? "bg-signal text-pitch" : value === "D" ? "bg-cyan text-pitch" : "bg-red-500 text-white"}`}>{value}</span>
}

function Table({ rows }) {
  return <Panel title="Standings" icon={<Trophy size={18} />}><div className="space-y-2">{rows.map((row) => <div key={row.club} className="grid grid-cols-[32px_1fr_42px_48px] items-center gap-2 rounded bg-white/[0.03] px-3 py-2 text-sm"><span className="text-slate-400">{row.rank}</span><b>{row.club}</b><span>{row.points}</span><span className="text-slate-400">{row.goal_difference}</span></div>)}</div></Panel>
}

function ChartRadar({ data }) {
  return <div className="h-72"><ResponsiveContainer width="100%" height="100%"><RadarChart data={data}><PolarGrid stroke="#29443a" /><PolarAngleAxis dataKey="metric" tick={{ fill: "#cbd5e1", fontSize: 12 }} /><Radar dataKey="value" stroke="#35f48b" fill="#35f48b" fillOpacity={0.35} /></RadarChart></ResponsiveContainer></div>
}

function Trend({ data }) {
  return <div className="h-72"><ResponsiveContainer width="100%" height="100%"><ComposedChart data={data}><CartesianGrid stroke="#20332c" vertical={false} /><XAxis dataKey="month" stroke="#94a3b8" /><YAxis stroke="#94a3b8" /><Tooltip contentStyle={tooltip} /><Area type="monotone" dataKey="g+a" stroke="#35f48b" fill="#35f48b" fillOpacity={0.2} /><Line type="monotone" dataKey="xg" stroke="#38d5ff" strokeWidth={2} /></ComposedChart></ResponsiveContainer></div>
}

function Compare({ players, selected }) {
  const rows = players.filter((item) => item.id !== selected.id).slice(0, 3)
  return <Panel title="Compare Players" icon={<Swords size={18} />}><div className="grid gap-3 md:grid-cols-3">{rows.map((item) => <div key={item.id} className="rounded bg-white/[0.03] p-3"><h3 className="font-bold">{selected.name} vs {item.name}</h3><Metric label="Goals" value={`${selected.stats.goals} - ${item.stats.goals}`} /><Metric label="Assists" value={`${selected.stats.assists} - ${item.stats.assists}`} /><Metric label="xG" value={`${selected.stats.xg} - ${item.stats.xg}`} /></div>)}</div></Panel>
}

const tooltip = { background: "#111827", border: "1px solid #263b35", color: "#f8fafc" }

export default App
