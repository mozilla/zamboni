UPDATE translations_seq SET id=LAST_INSERT_ID(id + 1);
SELECT LAST_INSERT_ID() FROM translations_seq INTO @id;
insert into translations (id, locale, localized_string) VALUES
                         ((SELECT @id), 'en-US', 'All Platforms');
INSERT INTO platforms (id, name) VALUES (9, (SELECT @id));

UPDATE translations_seq SET id=LAST_INSERT_ID(id + 1);
SELECT LAST_INSERT_ID() FROM translations_seq INTO @id;
INSERT INTO translations (id, locale, localized_string) VALUES
                         ((SELECT @id), 'en-US', 'allmobile');
UPDATE platforms SET shortname = @id WHERE id=9;
