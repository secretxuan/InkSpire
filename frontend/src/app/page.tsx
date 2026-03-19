export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-24">
      <div className="z-10 max-w-5xl w-full items-center justify-center font-mono text-sm">
        <h1 className="text-4xl font-bold text-center mb-4">
          Welcome to InkSpire
        </h1>
        <p className="text-center text-muted-foreground mb-8">
          AI-Powered Novel Generation Platform
        </p>
        <div className="flex gap-4 justify-center">
          <a
            href="/auth/login"
            className="px-4 py-2 bg-primary text-primary-foreground rounded-md hover:bg-primary/90"
          >
            Login
          </a>
          <a
            href="/auth/register"
            className="px-4 py-2 border border-input rounded-md hover:bg-accent"
          >
            Register
          </a>
        </div>
      </div>
    </main>
  )
}
