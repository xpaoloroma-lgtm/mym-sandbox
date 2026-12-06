-- Da eseguire una volta su Supabase (progetto OPEN) per completare la gestione dei trainer in Admin (6/12/2026).
-- Solo aggiunte: la produzione legge nome, attivo, pw_hash e non cambia niente.
alter table public.trainer add column if not exists nick text;
alter table public.trainer add column if not exists conta_ore boolean not null default true;
insert into public.trainer (nome, attivo, conta_ore) values ('PR', true, false) on conflict (nome) do update set conta_ore = false;
insert into public.trainer (nome, attivo, conta_ore) values ('VDR', false, false) on conflict (nome) do update set conta_ore = false, attivo = false;
