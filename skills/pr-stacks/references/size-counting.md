# What pr-size counts

It counts additions and deletions, skipping lockfiles, snapshots, generated files and translation catalogs. ARB, gettext and Apple string catalogs are excluded; JSON/YAML catalogs are excluded under `locale`, `locales`, `l10n`, `i18n` or `translations`, as are Android `res/values*/strings.xml` catalogs. Executable code still counts, including localization adapters; unrelated JSON/YAML data still counts. Thus 4,600 changed lines including 700 catalog lines counts as 3,900 and passes; with only 500 catalog lines it counts as 4,100 and fails (without a stack plan).
