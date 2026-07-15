CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    product_id VARCHAR(255) UNIQUE NOT NULL,
    title TEXT,
    category VARCHAR(500),
    havells_category VARCHAR(255),
    brand VARCHAR(255),
    avg_rating FLOAT DEFAULT 0.0,
    review_count INTEGER DEFAULT 0,
    price FLOAT,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS reviews (
    id SERIAL PRIMARY KEY,
    review_id VARCHAR(255) UNIQUE NOT NULL,
    product_id VARCHAR(255) REFERENCES products(product_id),
    rating FLOAT NOT NULL,
    review_text TEXT NOT NULL,
    review_title TEXT,
    cleaned_text TEXT,
    reviewer_id VARCHAR(255),
    verified_purchase BOOLEAN DEFAULT FALSE,
    helpful_votes INTEGER DEFAULT 0,
    review_date TIMESTAMP,
    source VARCHAR(50) DEFAULT 'amazon',
    raw_category VARCHAR(500),
    havells_category VARCHAR(255),
    language VARCHAR(10),
    is_spam BOOLEAN DEFAULT FALSE,
    embedding_id VARCHAR(255),
    aspects JSONB,
    sentiment JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_executions (
    id SERIAL PRIMARY KEY,
    workflow_id VARCHAR(255),
    trace_id VARCHAR(255),
    agent_name VARCHAR(100),
    task VARCHAR(255),
    status VARCHAR(50),
    input_payload JSONB,
    output_payload JSONB,
    execution_time_ms FLOAT,
    error TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS aspects (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,
    cluster_id INTEGER,
    keywords JSONB,
    review_count INTEGER DEFAULT 0,
    avg_sentiment FLOAT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS trends (
    id SERIAL PRIMARY KEY,
    aspect VARCHAR(255),
    product_id VARCHAR(255),
    period VARCHAR(50),
    period_start TIMESTAMP,
    period_end TIMESTAMP,
    review_count INTEGER DEFAULT 0,
    avg_sentiment FLOAT,
    complaint_count INTEGER DEFAULT 0,
    direction VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_reviews_review_id ON reviews(review_id);
CREATE INDEX IF NOT EXISTS idx_reviews_product_id ON reviews(product_id);
CREATE INDEX IF NOT EXISTS idx_reviews_date ON reviews(review_date);
CREATE INDEX IF NOT EXISTS idx_reviews_category ON reviews(havells_category);
CREATE INDEX IF NOT EXISTS idx_reviews_rating ON reviews(rating);
CREATE INDEX IF NOT EXISTS idx_agent_exec_workflow ON agent_executions(workflow_id);
CREATE INDEX IF NOT EXISTS idx_agent_exec_trace ON agent_executions(trace_id);
