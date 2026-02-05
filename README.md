# Abschlussarbeit von lars wigger

Auf oberster Ebene werden die Arbeit selbst sowie die Abschlusspräsentation (jeweils als pdf) abgelegt.

## figures
Hier befinden sich alle Abbildungen der Arbeit sowie deren Quellen (diese im Unterordner "figures-src").

## literature
Hier befinden sich die verwendeten Quellen im pdf-Format.

## thesis-src
Hier befindet sich der Quellcode der Arbeit (falls LaTeX verwendet wurde).

## source-code
Hier wird entweder der Code selbst oder das entsprechende Repository bzw. Release als [Git-Submodule](https://git-scm.com/book/en/v2/Git-Tools-Submodules) hinzugefügt.

### Hinzufügen eines Submodules (Release)

Zunächst muss ein *annotated* Tag in dem als Submodul hinzuzufügenden Repository erzeugt werden. Hierbei gilt zu beachten, dass im Vergleich zu einem *leightweigt* Tag ein *annotated* Tag als eigenes Objekt in git existiert und somit auch eine eigene *commit-hash* erhält (dadurch ist außerdem ersichtlich wer den Tag erzeugt hat)!

```bash
cd <git-repository>
git tag -a <version> -m 'Releasing version <version> (Thesis Submission)'
git push origin <version>
```

> *NOTE:* Hier die `<version>` des Tags anpassen: `v<MAJOR>.<MINOR>.<PATCH>` (zum Beispiel `v1.0.0`)

> *NOTE:* Es besteht ebenfalls die Möglichkeit Releases automatisch mithilfe einer CI/CD-Pipeline zu erzeugen, sobald ein neuer Tag im Default-Branch angelegt wird!

Alternativ kann ein Tag auch über das WebUI angelegt werden: **Repository > Tags > New tag**

Dann kann ein Release zu dem zuvor angelegt Tag erzeugt werden.

Dem Release können optional *Packages* hinzugefügt werden, die zuvor auf die [GitLab Package Registry](https://docs.gitlab.com/ee/development/packages/index.html) hochgeladen wurden.

Hochladen generischer release binaries (*Packages*)

```bash
curl --header "PRIVATE-TOKEN: <your_access_token>" \
     --upload-file <path/to/file.xy> \
     "https://code.dbis-pro1.fernuni-hagen.de/api/v4/projects/<project-id>/packages/generic/<bezeichnung>/<version>/<file.xy>"
```

> *NOTE:* Der benötigte *Access Token* (api access) kann unter **User Settings > Access Tokens** angelegt werden.

> *NOTE:* Bei der URL der *Package Registry* muss entsprechend die **Projekt-ID**, **der Name der Datei**, **die Version**, sowie die **Bezeichnung der Datei** angepasst werden!

Über die Kommandozeile kann dann mithilfe des GitLab [release-cli](https://gitlab.com/gitlab-org/release-cli/-/releases) das Release erzeugt werden:

```bash
release-cli \
--server-url https://code.dbis-pro1.fernuni-hagen.de \
--project-id <project-id> \
--private-token <your_access_token> \
create \
--name "Release <version> (Thesis Submission)" \
--description "Release for thesis <thesis title> by <name of student>" \
--tag-name "<version>" \
--assets-link '{"name":"<bezeichnung>", "url":"https://code.dbis-pro1.fernuni-hagen.de/api/v4/projects/<project-id>/packages/generic/<bezeichnung>/<version>/<file.xy>"}'
```

Ein Release kann ebenfalls direkt über die [GitLab API](https://docs.gitlab.com/ee/api/releases/#create-a-release) erzeugt werden

```bash
curl --request POST "https://code.dbis-pro1.fernuni-hagen.de/api/v4/projects/<priject-id>/releases" \
     --header 'Content-Type: application/json' \
     --header "PRIVATE-TOKEN: <your_access_token>" \
     --data '{ "name": "Release <version> (Thesis Submission)", "tag_name": "<version>", "description": "Release for thesis <thesis title> by <name of student>", "assets": { "links": [{ "name": "<bezeichnung>", "url": "https://code.dbis-pro1.fernuni-hagen.de/api/v4/projects/<project-id>/packages/generic/<bezeichnung>/<version>/<file.xy>" }] } }'
```

Alternative kann ein Release ebenfalls über das WebUI erzeugt werden: **Deployments > Releases > New release**.

Ein Release kann außerdem mithilfe der folgenden Aufrufe wieder gelöscht werden

Zunächst muss der entpsrechende Tag gelöscht werden

```bash
git tag -d <version>
git push --delete origin <version>
```

*NOTE:* Lokale Tags die auf dem remote Repository nicht mehr existieren können folgendermaßen gelöscht werden: `git fetch --prune --prune-tags`

Im Anschluss kann das Release entfernt werden

```bash
curl --request DELETE \
--header "PRIVATE-TOKEN: <your_access_token>" \
"https://code.fbi.h-da.de/api/v4/projects/<project-id>/releases/<version>"
```

Abschließend kann das Submudule folgendermaßen erzeugt werden

```bash
cd <thesis-repository>
git submodule add <code-repository>
cd <submodule-folder>
git checkout <version>
cd ..
git add .
// finally commit and push
```
