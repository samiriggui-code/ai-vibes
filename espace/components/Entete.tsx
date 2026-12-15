export function Entete({ nom, login }: { nom?: string; login?: string }) {
  return (
    <header className="entete">
      <a className="marque" href={login ? "/projets" : "/"}><span className="logo">av</span><span>ai-vibes</span>{nom && <span className="doux mono nom">{nom}</span>}</a>
      {login && (
        <div className="moi">
          <span className="avatar" aria-hidden>{login[0].toUpperCase()}</span><span>{login}</span>
          <form action="/auth/sortie" method="post"><button className="lien">Sortir</button></form>
        </div>
      )}
    </header>
  );
}
