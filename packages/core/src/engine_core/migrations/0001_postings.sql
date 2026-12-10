CREATE TABLE postings (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    source text NOT NULL CHECK (source IN ('greenhouse', 'ashby', 'lever')),
    company_slug text NOT NULL,
    company_name text NOT NULL,
    source_id text NOT NULL,
    title text NOT NULL,
    locations text[] NOT NULL DEFAULT '{}',
    workplace_type text NOT NULL
        CHECK (workplace_type IN ('onsite', 'hybrid', 'remote', 'unknown')),
    departments text[] NOT NULL DEFAULT '{}',
    team text,
    url text NOT NULL,
    apply_url text NOT NULL,
    description_text text NOT NULL,
    blocks jsonb NOT NULL,
    text_version integer NOT NULL,
    source_published_at timestamptz,
    source_updated_at timestamptz,
    first_seen_at timestamptz NOT NULL,
    last_seen_at timestamptz NOT NULL,
    closed_at timestamptz,
    consecutive_misses integer NOT NULL DEFAULT 0,
    first_missed_at timestamptz,
    UNIQUE (source, company_slug, source_id)
);

CREATE INDEX postings_source_company_slug_idx ON postings (source, company_slug);

CREATE TABLE posting_raw (
    posting_id uuid NOT NULL REFERENCES postings (id),
    fetched_at timestamptz NOT NULL,
    content_hash text NOT NULL,
    raw jsonb NOT NULL,
    PRIMARY KEY (posting_id, fetched_at)
);
