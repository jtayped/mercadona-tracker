import Link from "next/link";

export default async function HomePage() {
  // Fetch from the Docker internal network port
  const res = await fetch("http://backend:8000/api/products/", { cache: 'no-store' });
  let products = [];
  if (res.ok) {
    const payload = await res.json();
    products = payload.data || [];
  }

  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-gradient-to-b from-[#2e026d] to-[#15162c] text-white">
      <div className="container flex flex-col items-center justify-center gap-12 px-4 py-16">
        <h1 className="text-5xl font-extrabold tracking-tight text-white sm:text-[5rem]">
          Mercadona <span className="text-[hsl(280,100%,70%)]">Tracker</span>
        </h1>
        
        <div className="w-full max-w-4xl rounded-xl bg-white/10 p-6">
          <h2 className="text-3xl font-bold mb-6">Recent Products</h2>
          {products.length === 0 ? (
            <p>No products found or backend is unreachable.</p>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {products.map((p: any) => (
                <div key={p.id} className="bg-white/5 rounded-lg p-4 border border-white/10 shadow-lg hover:bg-white/10 transition-colors">
                  {p.thumbnail && (
                    <div className="relative w-full h-48 mb-4 rounded overflow-hidden flex items-center justify-center bg-white/10">
                      <img src={p.thumbnail} alt={p.name} className="object-contain max-h-full max-w-full" />
                    </div>
                  )}
                  <h3 className="font-bold text-lg mb-2 truncate" title={p.name}>{p.name}</h3>
                  <div className="flex flex-col gap-1 text-sm text-gray-300">
                    <p className="mb-2 line-clamp-2 text-white/70" title={p.description}>{p.description}</p>
                    <span>ID: {p.id}</span>
                    <span>Format: {p.is_pack ? "Pack" : "Unit"}</span>
                    <span>IVA: {p.iva}%</span>
                    {p.alcohol_by_volume && p.alcohol_by_volume !== "None" && (
                      <span>ABV: {p.alcohol_by_volume}</span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </main>
  );
}
