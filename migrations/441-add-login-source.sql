ALTER TABLE `users` ADD COLUMN `source` VARCHAR(10) NOT NULL DEFAULT 'unknown';

-- if you know a user record came from BrowserID, set the 'source' to 'bid'
-- Since BrowserID records do not have passwords, the following may also work.

-- UPDATE TABLE `users` SET `source`='bid' WHERE `password`='';
