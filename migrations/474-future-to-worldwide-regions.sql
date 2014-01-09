-- Got rid of FUTURE region and made it REST_OF_WORLD.
update addons_excluded_regions set region = 1 where region = 999;
