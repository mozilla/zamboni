CREATE TABLE `addons_hotness` (
    `id` int(11) UNSIGNED AUTO_INCREMENT NOT NULL PRIMARY KEY,
    `created` datetime NOT NULL,
    `modified` datetime NOT NULL,
    `addon_id` int(11) UNSIGNED NOT NULL,
    `value` double precision NOT NULL,
    `region` int(11) UNSIGNED NOT NULL,
    UNIQUE (`addon_id`, `region`)
) ENGINE=InnoDB CHARACTER SET utf8 COLLATE utf8_general_ci;

ALTER TABLE `addons_hotness` ADD CONSTRAINT `addons_hotness_addon_id_key` FOREIGN KEY (`addon_id`) REFERENCES `addons` (`id`);

CREATE INDEX `addons_hotness_addon_id_index` ON `addons_hotness` (`addon_id`);
CREATE INDEX `addons_hotness_region_index` ON `addons_hotness` (`region`);
