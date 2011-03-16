-- Moves nomination date from addon to version per bug 638855.
-- Also see migration 163 which adds the nomination column to versions.
UPDATE versions v
    SET nomination = (SELECT nominationdate
                      FROM addons WHERE id = v.addon_id)
    WHERE v.nomination IS NULL;
ALTER TABLE addons DROP COLUMN nominationdate;
