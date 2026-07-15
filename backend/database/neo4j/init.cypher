// Product nodes
CREATE CONSTRAINT product_id IF NOT EXISTS FOR (p:Product) REQUIRE p.product_id IS UNIQUE;

// Aspect nodes
CREATE CONSTRAINT aspect_name IF NOT EXISTS FOR (a:Aspect) REQUIRE a.name IS UNIQUE;

// Review nodes
CREATE CONSTRAINT review_id IF NOT EXISTS FOR (r:Review) REQUIRE r.review_id IS UNIQUE;

// Category nodes
CREATE CONSTRAINT category_name IF NOT EXISTS FOR (c:Category) REQUIRE c.name IS UNIQUE;

// RootCause nodes
CREATE CONSTRAINT rootcause_id IF NOT EXISTS FOR (rc:RootCause) REQUIRE rc.id IS UNIQUE;

// Indexes
CREATE INDEX product_category IF NOT EXISTS FOR (p:Product) ON (p.havells_category);
CREATE INDEX review_rating IF NOT EXISTS FOR (r:Review) ON (r.rating);
CREATE INDEX aspect_sentiment IF NOT EXISTS FOR (a:Aspect) ON (a.avg_sentiment);
