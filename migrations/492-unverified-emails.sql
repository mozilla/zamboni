-- add verified email flag for unverified email addresses
-- bug 794634

ALTER TABLE users ADD COLUMN `flags` UNSIGNED INT DEFAULT 0;

