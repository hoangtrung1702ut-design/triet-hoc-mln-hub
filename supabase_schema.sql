-- MLN Learning Hub – bảng lưu tiến độ trên Supabase (dùng chung dự án pldc-learning-hub, KHÔNG đụng bảng public.progress của PLDC)
-- Chạy trong Supabase Dashboard > SQL Editor > New query > Run.
-- Mỗi người dùng có đúng 1 dòng; Row Level Security bảo đảm không ai đọc hoặc sửa được dữ liệu của người khác.

create table if not exists public.progress_mln (
  user_id    uuid primary key references auth.users(id) on delete cascade,
  data       jsonb not null,
  updated_at timestamptz not null default now()
);

alter table public.progress_mln enable row level security;

drop policy if exists "mln_select_own" on public.progress_mln;
create policy "mln_select_own" on public.progress_mln for select to authenticated
  using ((select auth.uid()) = user_id);

drop policy if exists "mln_insert_own" on public.progress_mln;
create policy "mln_insert_own" on public.progress_mln for insert to authenticated
  with check ((select auth.uid()) = user_id);

drop policy if exists "mln_update_own" on public.progress_mln;
create policy "mln_update_own" on public.progress_mln for update to authenticated
  using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);

drop policy if exists "mln_delete_own" on public.progress_mln;
create policy "mln_delete_own" on public.progress_mln for delete to authenticated
  using ((select auth.uid()) = user_id);
