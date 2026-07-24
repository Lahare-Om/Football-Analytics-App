import { create } from "zustand"

const apiUrl = import.meta.env.VITE_API_URL ?? "/api"
const wsUrl =
  import.meta.env.VITE_WS_URL ??
  `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.host}/ws/live`

export const usePlatformStore = create((set, get) => ({
  liveMatches: [],
  standings: [],
  clubs: [],
  competitions: [],
  fantasy: [],
  news: [],
  players: [],
  predictions: [],
  tactical: null,
  activeMatch: null,
  isLoading: true,
  livePulse: null,
  dataStatus: null,
  async loadDashboard() {
    const [status, matches, table, clubs, players, competitions, predictions, news, fantasy, tactical] = await Promise.all([
      fetch(`${apiUrl}/data/status`).then((response) => response.json()),
      fetch(`${apiUrl}/matches/live`).then((response) => response.json()),
      fetch(`${apiUrl}/standings`).then((response) => response.json()),
      fetch(`${apiUrl}/clubs`).then((response) => response.json()),
      fetch(`${apiUrl}/players`).then((response) => response.json()),
      fetch(`${apiUrl}/competitions`).then((response) => response.json()),
      fetch(`${apiUrl}/predictions`).then((response) => response.json()),
      fetch(`${apiUrl}/news`).then((response) => response.json()),
      fetch(`${apiUrl}/fantasy`).then((response) => response.json()),
      fetch(`${apiUrl}/tactical`).then((response) => response.json()),
    ])

    set({
      liveMatches: matches,
      activeMatch: matches[0],
      dataStatus: status,
      standings: table,
      clubs,
      competitions,
      fantasy,
      news,
      players,
      predictions,
      tactical,
      isLoading: false,
    })
  },
  connectLiveFeed() {
    const socket = new WebSocket(wsUrl)
    socket.onmessage = (event) => {
      const match = JSON.parse(event.data)
      const current = get().liveMatches
      set({
        activeMatch: match,
        livePulse: match.pulse,
        liveMatches: current.map((item) => (item.id === match.id ? match : item)),
      })
    }
    socket.onerror = () => socket.close()
    return socket
  },
}))
