export function Entete({ nom, login, entrer }: { nom?: string; login?: string; entrer?: string }) {
  return (
    <header className="entete">
      <a className="marque" href="/"><span className="logo">av</span><span>ai-vibes</span>{nom && <span className="doux mono nom">{nom}</span>}</a>
      {!login && entrer && <a className="bouton plein" href={entrer}>Se connecter</a>}
      {login && (
        <div className="moi">
          <span className="avatar" aria-hidden>{login[0].toUpperCase()}</span><span>{login}</span>
          <form action="/auth/sortie" method="post"><button className="lien">Sortir</button></form>
        </div>
      )}
    </header>
  );
}
