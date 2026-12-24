create table nf_private.channel(id int primary key check(id=1), manifest jsonb not null, package jsonb not null);
alter table nf_private.channel enable row level security;
revoke all on nf_private.channel from public,anon,authenticated;
create function nf_private.get_update(download boolean) returns jsonb language sql stable security definer set search_path='' as $$
 select case when download then package else manifest end from nf_private.channel
 where id=1 and exists(select 1 from public.memberships where user_id=auth.uid())
$$;
revoke all on function nf_private.get_update(boolean) from public,anon;
grant execute on function nf_private.get_update(boolean) to authenticated;
create function public.nf_update(download boolean default false) returns jsonb language sql security invoker stable set search_path='' as $$select nf_private.get_update(download)$$;
revoke all on function public.nf_update(boolean) from public,anon;
grant execute on function public.nf_update(boolean) to authenticated;
