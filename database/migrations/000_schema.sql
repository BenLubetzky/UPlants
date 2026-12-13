-- UPlants: runnable schema of the public tables (pg_dump --schema-only of the live Supabase database).
-- Run it first, in the SQL Editor of a new Supabase project, then the files in migrations/ in order.
-- The migrations are safe to run on top of it: they add what lives outside "public"
-- (the sign-up trigger on auth.users, the Storage buckets) and the starting categories.

CREATE EXTENSION IF NOT EXISTS pg_trgm WITH SCHEMA extensions;
--
-- PostgreSQL database dump
--


-- Dumped from database version 17.11
-- Dumped by pg_dump version 17.12 (Debian 17.12-1.pgdg13+1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: public; Type: SCHEMA; Schema: -; Owner: -
--



--
-- Name: SCHEMA public; Type: COMMENT; Schema: -; Owner: -
--

COMMENT ON SCHEMA public IS 'standard public schema';


--
-- Name: content_source; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.content_source AS ENUM (
    'upload',
    'live'
);


--
-- Name: content_type; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.content_type AS ENUM (
    'photo',
    'video',
    'audio',
    'text'
);


--
-- Name: notification_type; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.notification_type AS ENUM (
    'new_post',
    'comment',
    'like',
    'rating',
    'follow',
    'message',
    'share'
);


--
-- Name: email_for_username(text); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.email_for_username(p_username text) RETURNS text
    LANGUAGE sql STABLE SECURITY DEFINER
    SET search_path TO ''
    AS $$
  select u.email
  from auth.users u
  join public.profiles p on p.id = u.id
  where lower(p.username) = lower(p_username);
$$;


--
-- Name: handle_new_user(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.handle_new_user() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  insert into public.profiles (id, username, display_name)
  values (
    new.id,
    new.raw_user_meta_data ->> 'username',
    coalesce(new.raw_user_meta_data ->> 'display_name', new.raw_user_meta_data ->> 'username')
  );
  return new;
end;
$$;


--
-- Name: my_dashboard_summary(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.my_dashboard_summary() RETURNS TABLE(total_posts bigint, total_views bigint, total_likes bigint, total_dislikes bigint, total_comments bigint, total_shares bigint, avg_rating numeric, followers bigint, following bigint)
    LANGUAGE sql STABLE
    SET search_path TO 'public'
    AS $$
  select
    count(*),
    coalesce(sum(view_count), 0),
    coalesce(sum(like_count), 0),
    coalesce(sum(dislike_count), 0),
    coalesce(sum(comment_count), 0),
    coalesce(sum(share_count), 0),
    round(coalesce(sum(rating_avg * rating_count) / nullif(sum(rating_count), 0), 0), 2),
    (select count(*) from public.follows where following_id = auth.uid()),
    (select count(*) from public.follows where follower_id  = auth.uid())
  from public.posts
  where author_id = auth.uid();
$$;


--
-- Name: notify_follow(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.notify_follow() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO 'public'
    AS $$
begin
  insert into public.notifications (user_id, actor_id, type)
  values (new.following_id, new.follower_id, 'follow');
  return null;
end $$;


--
-- Name: notify_followers_new_post(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.notify_followers_new_post() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO 'public'
    AS $$
begin
  insert into public.notifications (user_id, actor_id, type, post_id)
  select f.follower_id, new.author_id, 'new_post', new.id
    from public.follows f
   where f.following_id = new.author_id;
  return null;
end $$;


--
-- Name: notify_message(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.notify_message() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO 'public'
    AS $$
begin
  insert into public.notifications (user_id, actor_id, type, post_id, message_id)
  values (new.recipient_id, new.sender_id,
          case when new.shared_post_id is not null then 'share' else 'message' end::public.notification_type,
          new.shared_post_id, new.id);
  return null;
end $$;


--
-- Name: notify_post_author(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.notify_post_author() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO 'public'
    AS $$
declare
  v_actor  uuid;
  v_type   public.notification_type;
  v_author uuid;
begin
  if tg_table_name = 'comments' then
    v_actor := new.author_id; v_type := 'comment';
  elsif tg_table_name = 'reactions' then
    if new.value <> 1 then return null; end if;            -- only notify likes
    if tg_op = 'UPDATE' and old.value = 1 then return null; end if;
    v_actor := new.user_id; v_type := 'like';
  elsif tg_table_name = 'ratings' then
    v_actor := new.user_id; v_type := 'rating';
  end if;

  select author_id into v_author from public.posts where id = new.post_id;
  if v_author is not null and v_author <> v_actor then
    insert into public.notifications (user_id, actor_id, type, post_id)
    values (v_author, v_actor, v_type, new.post_id);
  end if;
  return null;
end $$;


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: categories; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.categories (
    id smallint NOT NULL,
    name text NOT NULL,
    slug text NOT NULL,
    icon text
);


--
-- Name: posts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.posts (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    author_id uuid NOT NULL,
    category_id smallint NOT NULL,
    content_type public.content_type NOT NULL,
    source public.content_source DEFAULT 'upload'::public.content_source NOT NULL,
    title text NOT NULL,
    description text,
    plant_species text,
    tags text[] DEFAULT '{}'::text[] NOT NULL,
    media_url text,
    thumbnail_url text,
    duration_seconds integer,
    latitude double precision,
    longitude double precision,
    location_name text,
    sensor_data jsonb,
    view_count integer DEFAULT 0 NOT NULL,
    like_count integer DEFAULT 0 NOT NULL,
    dislike_count integer DEFAULT 0 NOT NULL,
    comment_count integer DEFAULT 0 NOT NULL,
    share_count integer DEFAULT 0 NOT NULL,
    rating_avg numeric(3,2) DEFAULT 0 NOT NULL,
    rating_count integer DEFAULT 0 NOT NULL,
    interaction_count integer GENERATED ALWAYS AS (((((like_count + dislike_count) + comment_count) + share_count) + rating_count)) STORED,
    search_vector tsvector GENERATED ALWAYS AS (to_tsvector('english'::regconfig, ((((COALESCE(title, ''::text) || ' '::text) || COALESCE(description, ''::text)) || ' '::text) || COALESCE(plant_species, ''::text)))) STORED,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT posts_check CHECK (((content_type = 'text'::public.content_type) OR (media_url IS NOT NULL))),
    CONSTRAINT posts_description_check CHECK ((char_length(description) <= 2000)),
    CONSTRAINT posts_latitude_check CHECK (((latitude >= ('-90'::integer)::double precision) AND (latitude <= (90)::double precision))),
    CONSTRAINT posts_longitude_check CHECK (((longitude >= ('-180'::integer)::double precision) AND (longitude <= (180)::double precision))),
    CONSTRAINT posts_title_check CHECK (((char_length(title) >= 1) AND (char_length(title) <= 120)))
);


--
-- Name: profiles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.profiles (
    id uuid NOT NULL,
    username text NOT NULL,
    display_name text,
    bio text,
    avatar_url text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT profiles_bio_check CHECK ((char_length(bio) <= 500)),
    CONSTRAINT profiles_username_check CHECK ((username ~ '^[a-zA-Z0-9_.]{3,30}$'::text))
);


--
-- Name: posts_feed; Type: VIEW; Schema: public; Owner: -
--

CREATE VIEW public.posts_feed WITH (security_invoker='true') AS
 SELECT p.id,
    p.author_id,
    p.category_id,
    p.content_type,
    p.source,
    p.title,
    p.description,
    p.plant_species,
    p.tags,
    p.media_url,
    p.thumbnail_url,
    p.duration_seconds,
    p.latitude,
    p.longitude,
    p.location_name,
    p.sensor_data,
    p.view_count,
    p.like_count,
    p.dislike_count,
    p.comment_count,
    p.share_count,
    p.rating_avg,
    p.rating_count,
    p.interaction_count,
    p.created_at,
    p.updated_at,
    a.username AS author_username,
    a.display_name AS author_display_name,
    a.avatar_url AS author_avatar_url,
    c.name AS category_name,
    c.slug AS category_slug,
    round(((((((1)::double precision + ((p.rating_avg)::double precision * ln(((2 + p.rating_count))::double precision))) + ((2)::double precision * ln(((1 + p.interaction_count))::double precision))) + ln(((1 + p.view_count))::double precision)) / (sqrt(((EXTRACT(epoch FROM (now() - p.created_at)) / (3600)::numeric) + (2)::numeric)))::double precision))::numeric, 4) AS popularity_score
   FROM ((public.posts p
     JOIN public.profiles a ON ((a.id = p.author_id)))
     JOIN public.categories c ON ((c.id = p.category_id)));


--
-- Name: personalized_feed(integer, integer); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.personalized_feed(p_limit integer DEFAULT 20, p_offset integer DEFAULT 0) RETURNS SETOF public.posts_feed
    LANGUAGE sql STABLE
    SET search_path TO 'public'
    AS $$
  select f.*
    from public.posts_feed f
   where f.author_id is distinct from auth.uid()
   order by
     f.popularity_score * (
       1
       + case when exists (select 1 from public.follows fo
                            where fo.follower_id = auth.uid() and fo.following_id = f.author_id)
              then 1.5 else 0 end
       + case when exists (select 1 from public.user_interests ui
                            where ui.user_id = auth.uid() and ui.category_id = f.category_id)
              then 1.0 else 0 end
       + case when exists (select 1 from public.reactions r
                             join public.posts p2 on p2.id = r.post_id
                            where r.user_id = auth.uid() and r.value = 1
                              and p2.category_id = f.category_id)
              then 0.5 else 0 end
     ) desc,
     f.created_at desc
   limit p_limit offset p_offset;
$$;


--
-- Name: post_rating_histogram(uuid); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.post_rating_histogram(p_post_id uuid) RETURNS TABLE(stars integer, total bigint)
    LANGUAGE sql STABLE
    SET search_path TO 'public'
    AS $$
  select s.stars, count(r.stars)
    from generate_series(0, 5) as s(stars)
    left join public.ratings r on r.post_id = p_post_id and r.stars = s.stars
   group by s.stars
   order by s.stars;
$$;


--
-- Name: post_views_by_day(uuid, integer); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.post_views_by_day(p_post_id uuid, p_days integer DEFAULT 30) RETURNS TABLE(day date, views bigint)
    LANGUAGE sql STABLE
    SET search_path TO 'public'
    AS $$
  select d::date, count(v.id)
    from generate_series((current_date - (p_days - 1))::timestamp, current_date::timestamp, interval '1 day') d
    left join public.post_views v
           on v.post_id = p_post_id and v.viewed_at::date = d::date
   group by d
   order by d;
$$;


--
-- Name: refresh_post_rating(uuid); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.refresh_post_rating(p_post_id uuid) RETURNS void
    LANGUAGE sql SECURITY DEFINER
    SET search_path TO ''
    AS $$
  update public.posts
  set rating_count = s.n,
      rating_avg   = s.avg
  from (
    select count(*)::int as n, coalesce(round(avg(stars), 2), 0) as avg
    from public.ratings
    where post_id = p_post_id
  ) s
  where id = p_post_id;
$$;


--
-- Name: search_posts(text, integer, integer); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.search_posts(p_query text, p_limit integer DEFAULT 20, p_offset integer DEFAULT 0) RETURNS SETOF public.posts_feed
    LANGUAGE sql STABLE
    SET search_path TO 'public'
    AS $$
  select f.*
    from public.posts_feed f
    join public.posts p on p.id = f.id
   where p.search_vector @@ websearch_to_tsquery('english', p_query)
      or p_query ilike any (select '%' || t || '%' from unnest(p.tags) t)
   order by ts_rank(p.search_vector, websearch_to_tsquery('english', p_query)) desc,
            f.created_at desc
   limit p_limit offset p_offset;
$$;


--
-- Name: search_profiles(text, integer); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.search_profiles(p_query text, p_limit integer DEFAULT 20) RETURNS SETOF public.profiles
    LANGUAGE sql STABLE
    SET search_path TO 'public', 'extensions'
    AS $$
  select *
    from public.profiles
   where username ilike '%' || p_query || '%'
      or display_name ilike '%' || p_query || '%'
      or similarity(username, p_query) > 0.3
   order by similarity(username, p_query) desc, username
   limit p_limit;
$$;


--
-- Name: set_updated_at(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.set_updated_at() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO ''
    AS $$
begin
  new.updated_at := now();
  return new;
end;
$$;


--
-- Name: sync_comment_count(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.sync_comment_count() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  if tg_op = 'INSERT' then
    update public.posts set comment_count = comment_count + 1 where id = new.post_id;
  else
    update public.posts set comment_count = comment_count - 1 where id = old.post_id;
  end if;
  return null;
end;
$$;


--
-- Name: sync_rating_stats(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.sync_rating_stats() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  if tg_op in ('UPDATE', 'DELETE') then
    perform public.refresh_post_rating(old.post_id);
  end if;
  if tg_op = 'INSERT' or (tg_op = 'UPDATE' and new.post_id <> old.post_id) then
    perform public.refresh_post_rating(new.post_id);
  end if;
  return null;
end;
$$;


--
-- Name: sync_reaction_counts(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.sync_reaction_counts() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  if tg_op in ('UPDATE', 'DELETE') then
    update public.posts
    set like_count    = like_count    - (old.value = 1)::int,
        dislike_count = dislike_count - (old.value = -1)::int
    where id = old.post_id;
  end if;
  if tg_op in ('INSERT', 'UPDATE') then
    update public.posts
    set like_count    = like_count    + (new.value = 1)::int,
        dislike_count = dislike_count + (new.value = -1)::int
    where id = new.post_id;
  end if;
  return null;
end;
$$;


--
-- Name: sync_share_count(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.sync_share_count() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  if tg_op = 'INSERT' and new.shared_post_id is not null then
    update public.posts set share_count = share_count + 1 where id = new.shared_post_id;
  elsif tg_op = 'DELETE' and old.shared_post_id is not null then
    update public.posts set share_count = share_count - 1 where id = old.shared_post_id;
  end if;
  return null;
end;
$$;


--
-- Name: sync_view_count(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.sync_view_count() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO ''
    AS $$
begin
  if tg_op = 'INSERT' then
    update public.posts set view_count = view_count + 1 where id = new.post_id;
  else
    update public.posts set view_count = view_count - 1 where id = old.post_id;
  end if;
  return null;
end;
$$;


--
-- Name: categories_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.categories ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.categories_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: comments; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.comments (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    post_id uuid NOT NULL,
    author_id uuid NOT NULL,
    body text NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT comments_body_check CHECK (((char_length(body) >= 1) AND (char_length(body) <= 1000)))
);


--
-- Name: device_tokens; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.device_tokens (
    token text NOT NULL,
    user_id uuid NOT NULL,
    platform text DEFAULT 'android'::text NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: favorite_list_items; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.favorite_list_items (
    list_id uuid NOT NULL,
    post_id uuid NOT NULL,
    added_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: favorite_lists; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.favorite_lists (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    owner_id uuid NOT NULL,
    name text NOT NULL,
    is_public boolean DEFAULT false NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT favorite_lists_name_check CHECK (((char_length(name) >= 1) AND (char_length(name) <= 60)))
);


--
-- Name: follows; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.follows (
    follower_id uuid NOT NULL,
    following_id uuid NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT follows_check CHECK ((follower_id <> following_id)),
    CONSTRAINT follows_not_self CHECK ((follower_id <> following_id))
);


--
-- Name: messages; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.messages (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    sender_id uuid NOT NULL,
    recipient_id uuid NOT NULL,
    body text,
    shared_post_id uuid,
    read_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT messages_body_check CHECK ((char_length(body) <= 2000)),
    CONSTRAINT messages_check CHECK ((sender_id <> recipient_id)),
    CONSTRAINT messages_check1 CHECK (((body IS NOT NULL) OR (shared_post_id IS NOT NULL))),
    CONSTRAINT messages_not_self CHECK ((sender_id <> recipient_id))
);


--
-- Name: notifications; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.notifications (
    id bigint NOT NULL,
    user_id uuid NOT NULL,
    actor_id uuid,
    type public.notification_type NOT NULL,
    post_id uuid,
    message_id uuid,
    is_read boolean DEFAULT false NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: notifications_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.notifications ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.notifications_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: post_views; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.post_views (
    id bigint NOT NULL,
    post_id uuid NOT NULL,
    viewer_id uuid,
    viewed_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: post_views_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.post_views ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.post_views_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: ratings; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ratings (
    post_id uuid NOT NULL,
    user_id uuid NOT NULL,
    stars smallint NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT ratings_stars_check CHECK (((stars >= 0) AND (stars <= 5)))
);


--
-- Name: reactions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.reactions (
    post_id uuid NOT NULL,
    user_id uuid NOT NULL,
    value smallint NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT reactions_value_check CHECK ((value = ANY (ARRAY['-1'::integer, 1])))
);


--
-- Name: user_interests; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.user_interests (
    user_id uuid NOT NULL,
    category_id smallint NOT NULL
);


--
-- Name: categories categories_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.categories
    ADD CONSTRAINT categories_name_key UNIQUE (name);


--
-- Name: categories categories_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.categories
    ADD CONSTRAINT categories_pkey PRIMARY KEY (id);


--
-- Name: categories categories_slug_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.categories
    ADD CONSTRAINT categories_slug_key UNIQUE (slug);


--
-- Name: comments comments_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comments
    ADD CONSTRAINT comments_pkey PRIMARY KEY (id);


--
-- Name: device_tokens device_tokens_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.device_tokens
    ADD CONSTRAINT device_tokens_pkey PRIMARY KEY (token);


--
-- Name: favorite_list_items favorite_list_items_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.favorite_list_items
    ADD CONSTRAINT favorite_list_items_pkey PRIMARY KEY (list_id, post_id);


--
-- Name: favorite_lists favorite_lists_owner_id_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.favorite_lists
    ADD CONSTRAINT favorite_lists_owner_id_name_key UNIQUE (owner_id, name);


--
-- Name: favorite_lists favorite_lists_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.favorite_lists
    ADD CONSTRAINT favorite_lists_pkey PRIMARY KEY (id);


--
-- Name: follows follows_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.follows
    ADD CONSTRAINT follows_pkey PRIMARY KEY (follower_id, following_id);


--
-- Name: messages messages_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.messages
    ADD CONSTRAINT messages_pkey PRIMARY KEY (id);


--
-- Name: notifications notifications_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications
    ADD CONSTRAINT notifications_pkey PRIMARY KEY (id);


--
-- Name: post_views post_views_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.post_views
    ADD CONSTRAINT post_views_pkey PRIMARY KEY (id);


--
-- Name: posts posts_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.posts
    ADD CONSTRAINT posts_pkey PRIMARY KEY (id);


--
-- Name: profiles profiles_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.profiles
    ADD CONSTRAINT profiles_pkey PRIMARY KEY (id);


--
-- Name: profiles profiles_username_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.profiles
    ADD CONSTRAINT profiles_username_key UNIQUE (username);


--
-- Name: ratings ratings_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ratings
    ADD CONSTRAINT ratings_pkey PRIMARY KEY (post_id, user_id);


--
-- Name: reactions reactions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reactions
    ADD CONSTRAINT reactions_pkey PRIMARY KEY (post_id, user_id);


--
-- Name: user_interests user_interests_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_interests
    ADD CONSTRAINT user_interests_pkey PRIMARY KEY (user_id, category_id);


--
-- Name: comments_author_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX comments_author_idx ON public.comments USING btree (author_id);


--
-- Name: comments_post_created_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX comments_post_created_idx ON public.comments USING btree (post_id, created_at);


--
-- Name: comments_post_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX comments_post_idx ON public.comments USING btree (post_id, created_at);


--
-- Name: device_tokens_user_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX device_tokens_user_idx ON public.device_tokens USING btree (user_id);


--
-- Name: favorite_items_post_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX favorite_items_post_idx ON public.favorite_list_items USING btree (post_id);


--
-- Name: favorite_list_items_post_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX favorite_list_items_post_idx ON public.favorite_list_items USING btree (post_id);


--
-- Name: favorite_lists_owner_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX favorite_lists_owner_idx ON public.favorite_lists USING btree (owner_id);


--
-- Name: follows_following_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX follows_following_idx ON public.follows USING btree (following_id);


--
-- Name: messages_conversation_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX messages_conversation_idx ON public.messages USING btree (sender_id, recipient_id, created_at DESC);


--
-- Name: messages_recipient_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX messages_recipient_idx ON public.messages USING btree (recipient_id, created_at DESC);


--
-- Name: messages_sender_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX messages_sender_idx ON public.messages USING btree (sender_id, created_at DESC);


--
-- Name: messages_shared_post_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX messages_shared_post_idx ON public.messages USING btree (shared_post_id);


--
-- Name: notifications_actor_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notifications_actor_idx ON public.notifications USING btree (actor_id);


--
-- Name: notifications_message_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notifications_message_idx ON public.notifications USING btree (message_id);


--
-- Name: notifications_post_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notifications_post_idx ON public.notifications USING btree (post_id);


--
-- Name: notifications_user_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notifications_user_idx ON public.notifications USING btree (user_id, created_at DESC);


--
-- Name: post_views_post_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX post_views_post_idx ON public.post_views USING btree (post_id, viewed_at);


--
-- Name: post_views_viewer_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX post_views_viewer_idx ON public.post_views USING btree (viewer_id);


--
-- Name: posts_author_created_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX posts_author_created_idx ON public.posts USING btree (author_id, created_at DESC);


--
-- Name: posts_author_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX posts_author_idx ON public.posts USING btree (author_id, created_at DESC);


--
-- Name: posts_category_created_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX posts_category_created_idx ON public.posts USING btree (category_id, created_at DESC);


--
-- Name: posts_category_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX posts_category_idx ON public.posts USING btree (category_id, created_at DESC);


--
-- Name: posts_created_at_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX posts_created_at_idx ON public.posts USING btree (created_at DESC);


--
-- Name: posts_created_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX posts_created_idx ON public.posts USING btree (created_at DESC);


--
-- Name: posts_interactions_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX posts_interactions_idx ON public.posts USING btree (interaction_count DESC);


--
-- Name: posts_rating_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX posts_rating_idx ON public.posts USING btree (rating_avg DESC);


--
-- Name: posts_search_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX posts_search_idx ON public.posts USING gin (search_vector);


--
-- Name: posts_tags_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX posts_tags_idx ON public.posts USING gin (tags);


--
-- Name: posts_views_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX posts_views_idx ON public.posts USING btree (view_count DESC);


--
-- Name: profiles_display_name_trgm_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX profiles_display_name_trgm_idx ON public.profiles USING gin (display_name extensions.gin_trgm_ops);


--
-- Name: profiles_username_lower_key; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX profiles_username_lower_key ON public.profiles USING btree (lower(username));


--
-- Name: profiles_username_trgm_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX profiles_username_trgm_idx ON public.profiles USING gin (username extensions.gin_trgm_ops);


--
-- Name: ratings_user_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ratings_user_idx ON public.ratings USING btree (user_id);


--
-- Name: reactions_user_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX reactions_user_idx ON public.reactions USING btree (user_id);


--
-- Name: user_interests_category_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX user_interests_category_idx ON public.user_interests USING btree (category_id);


--
-- Name: comments comments_notify; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER comments_notify AFTER INSERT ON public.comments FOR EACH ROW EXECUTE FUNCTION public.notify_post_author();


--
-- Name: follows follows_notify; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER follows_notify AFTER INSERT ON public.follows FOR EACH ROW EXECUTE FUNCTION public.notify_follow();


--
-- Name: messages messages_notify; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER messages_notify AFTER INSERT ON public.messages FOR EACH ROW EXECUTE FUNCTION public.notify_message();


--
-- Name: posts posts_notify; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER posts_notify AFTER INSERT ON public.posts FOR EACH ROW EXECUTE FUNCTION public.notify_followers_new_post();


--
-- Name: ratings ratings_notify; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER ratings_notify AFTER INSERT ON public.ratings FOR EACH ROW EXECUTE FUNCTION public.notify_post_author();


--
-- Name: reactions reactions_notify; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER reactions_notify AFTER INSERT OR UPDATE ON public.reactions FOR EACH ROW EXECUTE FUNCTION public.notify_post_author();


--
-- Name: posts set_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER set_updated_at BEFORE UPDATE OF category_id, content_type, title, description, plant_species, tags, media_url, thumbnail_url, location_name ON public.posts FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: profiles set_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER set_updated_at BEFORE UPDATE ON public.profiles FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: ratings set_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER set_updated_at BEFORE UPDATE ON public.ratings FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: comments sync_comment_count; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER sync_comment_count AFTER INSERT OR DELETE ON public.comments FOR EACH ROW EXECUTE FUNCTION public.sync_comment_count();


--
-- Name: ratings sync_rating_stats; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER sync_rating_stats AFTER INSERT OR DELETE OR UPDATE ON public.ratings FOR EACH ROW EXECUTE FUNCTION public.sync_rating_stats();


--
-- Name: reactions sync_reaction_counts; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER sync_reaction_counts AFTER INSERT OR DELETE OR UPDATE ON public.reactions FOR EACH ROW EXECUTE FUNCTION public.sync_reaction_counts();


--
-- Name: messages sync_share_count; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER sync_share_count AFTER INSERT OR DELETE ON public.messages FOR EACH ROW EXECUTE FUNCTION public.sync_share_count();


--
-- Name: post_views sync_view_count; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER sync_view_count AFTER INSERT OR DELETE ON public.post_views FOR EACH ROW EXECUTE FUNCTION public.sync_view_count();


--
-- Name: comments comments_author_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comments
    ADD CONSTRAINT comments_author_id_fkey FOREIGN KEY (author_id) REFERENCES public.profiles(id) ON DELETE CASCADE;


--
-- Name: comments comments_post_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comments
    ADD CONSTRAINT comments_post_id_fkey FOREIGN KEY (post_id) REFERENCES public.posts(id) ON DELETE CASCADE;


--
-- Name: device_tokens device_tokens_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.device_tokens
    ADD CONSTRAINT device_tokens_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.profiles(id) ON DELETE CASCADE;


--
-- Name: favorite_list_items favorite_list_items_list_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.favorite_list_items
    ADD CONSTRAINT favorite_list_items_list_id_fkey FOREIGN KEY (list_id) REFERENCES public.favorite_lists(id) ON DELETE CASCADE;


--
-- Name: favorite_list_items favorite_list_items_post_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.favorite_list_items
    ADD CONSTRAINT favorite_list_items_post_id_fkey FOREIGN KEY (post_id) REFERENCES public.posts(id) ON DELETE CASCADE;


--
-- Name: favorite_lists favorite_lists_owner_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.favorite_lists
    ADD CONSTRAINT favorite_lists_owner_id_fkey FOREIGN KEY (owner_id) REFERENCES public.profiles(id) ON DELETE CASCADE;


--
-- Name: follows follows_follower_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.follows
    ADD CONSTRAINT follows_follower_id_fkey FOREIGN KEY (follower_id) REFERENCES public.profiles(id) ON DELETE CASCADE;


--
-- Name: follows follows_following_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.follows
    ADD CONSTRAINT follows_following_id_fkey FOREIGN KEY (following_id) REFERENCES public.profiles(id) ON DELETE CASCADE;


--
-- Name: messages messages_recipient_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.messages
    ADD CONSTRAINT messages_recipient_id_fkey FOREIGN KEY (recipient_id) REFERENCES public.profiles(id) ON DELETE CASCADE;


--
-- Name: messages messages_sender_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.messages
    ADD CONSTRAINT messages_sender_id_fkey FOREIGN KEY (sender_id) REFERENCES public.profiles(id) ON DELETE CASCADE;


--
-- Name: messages messages_shared_post_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.messages
    ADD CONSTRAINT messages_shared_post_id_fkey FOREIGN KEY (shared_post_id) REFERENCES public.posts(id) ON DELETE SET NULL;


--
-- Name: notifications notifications_actor_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications
    ADD CONSTRAINT notifications_actor_id_fkey FOREIGN KEY (actor_id) REFERENCES public.profiles(id) ON DELETE SET NULL;


--
-- Name: notifications notifications_message_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications
    ADD CONSTRAINT notifications_message_id_fkey FOREIGN KEY (message_id) REFERENCES public.messages(id) ON DELETE CASCADE;


--
-- Name: notifications notifications_post_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications
    ADD CONSTRAINT notifications_post_id_fkey FOREIGN KEY (post_id) REFERENCES public.posts(id) ON DELETE CASCADE;


--
-- Name: notifications notifications_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications
    ADD CONSTRAINT notifications_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.profiles(id) ON DELETE CASCADE;


--
-- Name: post_views post_views_post_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.post_views
    ADD CONSTRAINT post_views_post_id_fkey FOREIGN KEY (post_id) REFERENCES public.posts(id) ON DELETE CASCADE;


--
-- Name: post_views post_views_viewer_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.post_views
    ADD CONSTRAINT post_views_viewer_id_fkey FOREIGN KEY (viewer_id) REFERENCES public.profiles(id) ON DELETE SET NULL;


--
-- Name: posts posts_author_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.posts
    ADD CONSTRAINT posts_author_id_fkey FOREIGN KEY (author_id) REFERENCES public.profiles(id) ON DELETE CASCADE;


--
-- Name: posts posts_category_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.posts
    ADD CONSTRAINT posts_category_id_fkey FOREIGN KEY (category_id) REFERENCES public.categories(id);


--
-- Name: profiles profiles_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.profiles
    ADD CONSTRAINT profiles_id_fkey FOREIGN KEY (id) REFERENCES auth.users(id) ON DELETE CASCADE;


--
-- Name: ratings ratings_post_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ratings
    ADD CONSTRAINT ratings_post_id_fkey FOREIGN KEY (post_id) REFERENCES public.posts(id) ON DELETE CASCADE;


--
-- Name: ratings ratings_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ratings
    ADD CONSTRAINT ratings_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.profiles(id) ON DELETE CASCADE;


--
-- Name: reactions reactions_post_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reactions
    ADD CONSTRAINT reactions_post_id_fkey FOREIGN KEY (post_id) REFERENCES public.posts(id) ON DELETE CASCADE;


--
-- Name: reactions reactions_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reactions
    ADD CONSTRAINT reactions_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.profiles(id) ON DELETE CASCADE;


--
-- Name: user_interests user_interests_category_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_interests
    ADD CONSTRAINT user_interests_category_id_fkey FOREIGN KEY (category_id) REFERENCES public.categories(id) ON DELETE CASCADE;


--
-- Name: user_interests user_interests_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_interests
    ADD CONSTRAINT user_interests_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.profiles(id) ON DELETE CASCADE;


--
-- Name: categories; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.categories ENABLE ROW LEVEL SECURITY;

--
-- Name: categories categories: public read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "categories: public read" ON public.categories FOR SELECT TO authenticated, anon USING (true);


--
-- Name: comments; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.comments ENABLE ROW LEVEL SECURITY;

--
-- Name: comments comments: delete own or on own post; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "comments: delete own or on own post" ON public.comments FOR DELETE TO authenticated USING (((author_id = ( SELECT auth.uid() AS uid)) OR (EXISTS ( SELECT 1
   FROM public.posts p
  WHERE ((p.id = comments.post_id) AND (p.author_id = ( SELECT auth.uid() AS uid)))))));


--
-- Name: comments comments: insert own; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "comments: insert own" ON public.comments FOR INSERT TO authenticated WITH CHECK ((author_id = ( SELECT auth.uid() AS uid)));


--
-- Name: comments comments: public read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "comments: public read" ON public.comments FOR SELECT TO authenticated, anon USING (true);


--
-- Name: comments comments: update own; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "comments: update own" ON public.comments FOR UPDATE TO authenticated USING ((author_id = ( SELECT auth.uid() AS uid))) WITH CHECK ((author_id = ( SELECT auth.uid() AS uid)));


--
-- Name: device_tokens; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.device_tokens ENABLE ROW LEVEL SECURITY;

--
-- Name: device_tokens device_tokens: manage own; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "device_tokens: manage own" ON public.device_tokens TO authenticated USING ((user_id = ( SELECT auth.uid() AS uid))) WITH CHECK ((user_id = ( SELECT auth.uid() AS uid)));


--
-- Name: favorite_list_items; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.favorite_list_items ENABLE ROW LEVEL SECURITY;

--
-- Name: favorite_list_items favorite_list_items: manage own; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "favorite_list_items: manage own" ON public.favorite_list_items TO authenticated USING ((EXISTS ( SELECT 1
   FROM public.favorite_lists l
  WHERE ((l.id = favorite_list_items.list_id) AND (l.owner_id = ( SELECT auth.uid() AS uid)))))) WITH CHECK ((EXISTS ( SELECT 1
   FROM public.favorite_lists l
  WHERE ((l.id = favorite_list_items.list_id) AND (l.owner_id = ( SELECT auth.uid() AS uid))))));


--
-- Name: favorite_list_items favorite_list_items: read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "favorite_list_items: read" ON public.favorite_list_items FOR SELECT TO authenticated, anon USING ((EXISTS ( SELECT 1
   FROM public.favorite_lists l
  WHERE ((l.id = favorite_list_items.list_id) AND (l.is_public OR (l.owner_id = ( SELECT auth.uid() AS uid)))))));


--
-- Name: favorite_lists; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.favorite_lists ENABLE ROW LEVEL SECURITY;

--
-- Name: favorite_lists favorite_lists: manage own; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "favorite_lists: manage own" ON public.favorite_lists TO authenticated USING ((owner_id = ( SELECT auth.uid() AS uid))) WITH CHECK ((owner_id = ( SELECT auth.uid() AS uid)));


--
-- Name: favorite_lists favorite_lists: read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "favorite_lists: read" ON public.favorite_lists FOR SELECT TO authenticated, anon USING ((is_public OR (owner_id = ( SELECT auth.uid() AS uid))));


--
-- Name: follows; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.follows ENABLE ROW LEVEL SECURITY;

--
-- Name: follows follows: follow; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "follows: follow" ON public.follows FOR INSERT TO authenticated WITH CHECK ((follower_id = ( SELECT auth.uid() AS uid)));


--
-- Name: follows follows: public read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "follows: public read" ON public.follows FOR SELECT TO authenticated, anon USING (true);


--
-- Name: follows follows: unfollow; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "follows: unfollow" ON public.follows FOR DELETE TO authenticated USING ((follower_id = ( SELECT auth.uid() AS uid)));


--
-- Name: messages; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.messages ENABLE ROW LEVEL SECURITY;

--
-- Name: messages messages: mark as read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "messages: mark as read" ON public.messages FOR UPDATE TO authenticated USING ((recipient_id = ( SELECT auth.uid() AS uid))) WITH CHECK ((recipient_id = ( SELECT auth.uid() AS uid)));


--
-- Name: messages messages: read own; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "messages: read own" ON public.messages FOR SELECT TO authenticated USING (((sender_id = ( SELECT auth.uid() AS uid)) OR (recipient_id = ( SELECT auth.uid() AS uid))));


--
-- Name: messages messages: send; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "messages: send" ON public.messages FOR INSERT TO authenticated WITH CHECK ((sender_id = ( SELECT auth.uid() AS uid)));


--
-- Name: notifications; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;

--
-- Name: notifications notifications: delete own; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "notifications: delete own" ON public.notifications FOR DELETE TO authenticated USING ((user_id = ( SELECT auth.uid() AS uid)));


--
-- Name: notifications notifications: mark as read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "notifications: mark as read" ON public.notifications FOR UPDATE TO authenticated USING ((user_id = ( SELECT auth.uid() AS uid))) WITH CHECK ((user_id = ( SELECT auth.uid() AS uid)));


--
-- Name: notifications notifications: read own; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "notifications: read own" ON public.notifications FOR SELECT TO authenticated USING ((user_id = ( SELECT auth.uid() AS uid)));


--
-- Name: post_views; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.post_views ENABLE ROW LEVEL SECURITY;

--
-- Name: post_views post_views: read own or on own posts; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "post_views: read own or on own posts" ON public.post_views FOR SELECT TO authenticated USING (((viewer_id = ( SELECT auth.uid() AS uid)) OR (EXISTS ( SELECT 1
   FROM public.posts p
  WHERE ((p.id = post_views.post_id) AND (p.author_id = ( SELECT auth.uid() AS uid)))))));


--
-- Name: post_views post_views: record; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "post_views: record" ON public.post_views FOR INSERT TO authenticated, anon WITH CHECK (((viewer_id IS NULL) OR (viewer_id = ( SELECT auth.uid() AS uid))));


--
-- Name: posts; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.posts ENABLE ROW LEVEL SECURITY;

--
-- Name: posts posts: delete own; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "posts: delete own" ON public.posts FOR DELETE TO authenticated USING ((author_id = ( SELECT auth.uid() AS uid)));


--
-- Name: posts posts: insert own; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "posts: insert own" ON public.posts FOR INSERT TO authenticated WITH CHECK ((author_id = ( SELECT auth.uid() AS uid)));


--
-- Name: posts posts: public read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "posts: public read" ON public.posts FOR SELECT TO authenticated, anon USING (true);


--
-- Name: posts posts: update own; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "posts: update own" ON public.posts FOR UPDATE TO authenticated USING ((author_id = ( SELECT auth.uid() AS uid))) WITH CHECK ((author_id = ( SELECT auth.uid() AS uid)));


--
-- Name: profiles; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;

--
-- Name: profiles profiles: public read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "profiles: public read" ON public.profiles FOR SELECT TO authenticated, anon USING (true);


--
-- Name: profiles profiles: update own; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "profiles: update own" ON public.profiles FOR UPDATE TO authenticated USING ((id = ( SELECT auth.uid() AS uid))) WITH CHECK ((id = ( SELECT auth.uid() AS uid)));


--
-- Name: ratings; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.ratings ENABLE ROW LEVEL SECURITY;

--
-- Name: ratings ratings: manage own; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "ratings: manage own" ON public.ratings TO authenticated USING ((user_id = ( SELECT auth.uid() AS uid))) WITH CHECK ((user_id = ( SELECT auth.uid() AS uid)));


--
-- Name: ratings ratings: public read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "ratings: public read" ON public.ratings FOR SELECT TO authenticated, anon USING (true);


--
-- Name: reactions; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.reactions ENABLE ROW LEVEL SECURITY;

--
-- Name: reactions reactions: manage own; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "reactions: manage own" ON public.reactions TO authenticated USING ((user_id = ( SELECT auth.uid() AS uid))) WITH CHECK ((user_id = ( SELECT auth.uid() AS uid)));


--
-- Name: reactions reactions: public read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "reactions: public read" ON public.reactions FOR SELECT TO authenticated, anon USING (true);


--
-- Name: user_interests; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.user_interests ENABLE ROW LEVEL SECURITY;

--
-- Name: user_interests user_interests: manage own; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY "user_interests: manage own" ON public.user_interests TO authenticated USING ((user_id = ( SELECT auth.uid() AS uid))) WITH CHECK ((user_id = ( SELECT auth.uid() AS uid)));


--
-- PostgreSQL database dump complete
--


