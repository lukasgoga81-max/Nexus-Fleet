create schema if not exists nf_private;
revoke all on schema nf_private from public,anon,authenticated;
grant usage on schema nf_private to authenticated;
create table nf_private.root_account(email text primary key,account uuid unique references auth.users(id) on delete set null);
create table nf_private.requests(account uuid primary key references auth.users(id) on delete cascade, title text not null, created_at timestamptz not null default now());
create table nf_private.plans(company uuid primary key references public.companies(id) on delete cascade, rev bigint not null, payload jsonb not null, modified timestamptz not null default now(), author uuid references auth.users(id) on delete set null);
alter table nf_private.root_account enable row level security;
alter table nf_private.requests enable row level security;
alter table nf_private.plans enable row level security;
revoke all on all tables in schema nf_private from public,anon,authenticated;
revoke execute on function public.create_company(text) from public,anon,authenticated;
create function nf_private.fleet(action text, args jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
declare
 u uuid:=auth.uid(); mail text; root boolean; cid uuid:=(args->>'company')::uuid; target uuid;
 title text:=trim(args->>'name'); rights text; v bigint; state jsonb; stamp timestamptz;
begin
 select lower(email) into mail from auth.users where id=u and email_confirmed_at is not null and not coalesce(is_anonymous,false);
 if mail is null then raise exception 'VERIFY_EMAIL'; end if;
 if action='profile' then
   update nf_private.root_account set account=u where account is null and email=mail;
   if found then
     insert into public.companies(name,is_demo) values('Moja firma',false) returning id into cid;
     insert into public.memberships(company_id,user_id,role) values(cid,u,'admin');
   end if;
 end if;
 root:=exists(select 1 from nf_private.root_account where account=u);
 if action='profile' then
  return jsonb_build_object('owner',root,'companies',coalesce((select jsonb_agg(jsonb_build_object('id',c.id,'name',c.name,'role',m.role) order by c.created_at) from public.companies c join public.memberships m on m.company_id=c.id where m.user_id=u and m.role in ('admin','dispatcher','manager')),'[]'::jsonb),
  'pending',(select requests.title from nf_private.requests where account=u),
  'requests',case when root then coalesce((select jsonb_agg(jsonb_build_object('id',r.account,'name',r.title,'email',a.email)) from nf_private.requests r join auth.users a on a.id=r.account),'[]'::jsonb) end);
 elsif action='request' then
  if title is null or length(title) not between 2 and 120 then raise exception 'NAME'; end if;
  insert into nf_private.requests(account,title) values(u,title) on conflict(account) do update set title=excluded.title;
  return 'true';
 elsif action in ('approve','reject') and root then
  target:=(args->>'id')::uuid;
  delete from nf_private.requests where account=target returning requests.title into title;
  if not found then raise exception 'MISSING'; end if;
  if action='approve' then
    insert into public.companies(name,is_demo) values(title,false) returning id into cid;
    insert into public.memberships(company_id,user_id,role) values(cid,target,'admin');
  end if;
  return 'true';
 end if;
 select role into rights from public.memberships where company_id=cid and user_id=u for share;
 if rights is null or rights not in ('admin','dispatcher','manager') then raise exception 'NO_ACCESS'; end if;
 if action='read' then
  select rev,modified,case when rev=coalesce((args->>'rev')::bigint,-1) then null else payload end into v,stamp,state from nf_private.plans where company=cid;
  return jsonb_build_object('rev',coalesce(v,0),'state',state,'time',stamp);
 elsif action='write' and rights in ('admin','dispatcher') then
  state:=args->'state';v:=(args->>'rev')::bigint;
  if v is null or v<0 or jsonb_typeof(state->'fleet') is distinct from 'array' or jsonb_typeof(state->'jobs') is distinct from 'array' or octet_length(state::text)>4800000 then raise exception 'INVALID_DATA'; end if;
  if v=0 then
    insert into nf_private.plans(company,rev,payload,author) values(cid,1,state,u) on conflict do nothing returning rev into v;
  else
    update nf_private.plans set rev=rev+1,payload=state,modified=now(),author=u where company=cid and rev=v returning rev into v;
  end if;
  if not found then raise exception 'CONFLICT'; end if;
  return jsonb_build_object('rev',v);
 elsif rights='admin' then
  if action='rename' then
   if title is null or length(title) not between 2 and 120 then raise exception 'NAME'; end if;
   update public.companies set name=title where id=cid;
  elsif action='team' then
   return (select jsonb_agg(jsonb_build_object('id',a.id,'email',a.email,'role',m.role) order by a.email) from public.memberships m join auth.users a on a.id=m.user_id where m.company_id=cid);
  elsif action='add' then
   select id into target from auth.users where lower(email)=lower(trim(args->>'email')) and email_confirmed_at is not null;
   if target is null or target=u then raise exception 'USER_MISSING'; end if;
   if coalesce(args->>'role','') not in ('dispatcher','manager') then raise exception 'ROLE'; end if;
   insert into public.memberships(company_id,user_id,role) values(cid,target,args->>'role') on conflict(company_id,user_id) do update set role=excluded.role where public.memberships.role in ('dispatcher','manager');
  elsif action='remove' then
   delete from public.memberships where company_id=cid and user_id=(args->>'id')::uuid and user_id<>u and role in ('dispatcher','manager');
  else raise exception 'NO_ACCESS'; end if;
  return 'true';
 end if;
 raise exception 'NO_ACCESS';
end $$;
revoke all on function nf_private.fleet(text,jsonb) from public,anon,authenticated;
grant execute on function nf_private.fleet(text,jsonb) to authenticated;
create function public.nf_fleet(action text,args jsonb default '{}') returns jsonb language sql security invoker set search_path='' as $$select nf_private.fleet(action,args)$$;
revoke all on function public.nf_fleet(text,jsonb) from public,anon;
grant execute on function public.nf_fleet(text,jsonb) to authenticated;
