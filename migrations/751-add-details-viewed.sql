CREATE TABLE users_details_view (
    id int(11) unsigned AUTO_INCREMENT NOT NULL PRIMARY KEY,
    created datetime NOT NULL,
    modified datetime NOT NULL,
    addon_id int(11) unsigned NOT NULL,
    user_id int(11) unsigned NOT NULL,
    UNIQUE (addon_id, user_id)
) ENGINE=InnoDB CHARACTER SET utf8 COLLATE utf8_general_ci;

ALTER TABLE users_details_view ADD CONSTRAINT users_details_view_addon_fk FOREIGN KEY (addon_id) REFERENCES addons (id) ON DELETE CASCADE;
ALTER TABLE users_details_view ADD CONSTRAINT users_details_view_user_fk FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE;
CREATE INDEX users_details_view_addon_idx ON users_details_view (addon_id);
CREATE INDEX users_details_view_user_idx ON users_details_view (user_id);
