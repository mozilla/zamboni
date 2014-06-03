CREATE TABLE `mkt_feed_brand` (
    `id` int(11) unsigned AUTO_INCREMENT NOT NULL PRIMARY KEY,
    `created` datetime NOT NULL,
    `modified` datetime NOT NULL,
    `brand_type` int(11) UNSIGNED NOT NULL,
    `layout` int(11) UNSIGNED NOT NULL,
    `slug` varchar(30) NOT NULL UNIQUE
);

CREATE TABLE `mkt_feed_brand_membership` (
    `id` int(11) unsigned AUTO_INCREMENT NOT NULL PRIMARY KEY,
    `created` datetime NOT NULL,
    `modified` datetime NOT NULL,
    `app_id` int(11) UNSIGNED NOT NULL,
    `order` tinyint(1) UNSIGNED NOT NULL,
    `brand_id` int(11) UNSIGNED NOT NULL,
    UNIQUE (`brand_id`, `app_id`)
);

ALTER TABLE `mkt_feed_brand_membership` ADD CONSTRAINT `mkt_feed_brand_membership_app_id`
    FOREIGN KEY (`app_id`) REFERENCES `addons` (`id`);
ALTER TABLE `mkt_feed_brand_membership` ADD CONSTRAINT `mkt_feed_brand_membership_brand_id`
    FOREIGN KEY (`brand_id`) REFERENCES `mkt_feed_brand` (`id`);

ALTER TABLE `mkt_feed_item` ADD `editorial_brand_id` int(11) UNSIGNED NULL;
