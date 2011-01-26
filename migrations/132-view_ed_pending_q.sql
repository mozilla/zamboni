-- bug 622172
CREATE OR REPLACE VIEW view_ed_pending_q AS
    SELECT
        addons.id,
        versions.id as version_id,
        files.id as file_id,
        addons.status as addon_status,
        files.status as file_status,
        CONCAT_WS(' ', tr.localized_string,
                  versions.version) as addon_name,
        addons.addontype_id as addon_type_id,
        addons.adminreview as admin_review,
        addons.sitespecific as is_site_specific,
        files.platform_id,
        TIMESTAMPDIFF(DAY, versions.created,
                      NOW()) as waiting_time_days,
        TIMESTAMPDIFF(HOUR, versions.created,
                      NOW()) as waiting_time_hours,
        GROUP_CONCAT(apps.application_id) as applications
    FROM files
    JOIN versions ON (files.version_id = versions.id)
    JOIN addons ON (versions.addon_id = addons.id)
    JOIN applications_versions as apps on versions.id = apps.version_id
    JOIN translations AS tr ON (tr.id = addons.name
                                AND tr.locale = addons.defaultlocale)
    -- STATUS_UNREVIEWED
    WHERE files.status=1
    -- STATUS_PUBLIC
    AND addons.status=4
    GROUP BY 1, 2;
