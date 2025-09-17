export async function findSuperNovaBase(): Promise<string | null> {
  const ports = [9000, 9001, 9002, 8001, 8002, 8003]
  for (const port of ports) {
    try {
      const res = await fetch(`http://localhost:${port}/health`, { method: 'GET' })
      if (res.ok) {
        const data = await res.json().catch(() => null)
        if (data && (data.enhanced_ai || data.api)) {
          return `http://localhost:${port}`
        }
      }
    } catch {}
  }
  return null
}

