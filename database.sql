create table if not exists public.geek_battle_scores (
  id integer primary key check (id = 1),
  player1_score bigint not null default 0 check (player1_score between 0 and 1000000000),
  player2_score bigint not null default 0 check (player2_score between 0 and 1000000000),
  updated_at timestamptz not null default now()
);

insert into public.geek_battle_scores (id) values (1)
on conflict (id) do nothing;

create table if not exists public.geek_battle_history (
  id bigint generated always as identity primary key,
  player text not null check (player in ('1','2')),
  change bigint not null,
  new_score bigint not null,
  created_at timestamptz not null default now()
);

-- L'API utilise la clé secrète Supabase côté serveur. Ne mets JAMAIS cette clé dans l'application Windows.
