# Verificar una versión

Para quien instala `devkit` y quiere confirmar que los archivos de PyPI
salieron de este repositorio y del flujo `release.yml`, sin cambios en el
camino. Cada versión publicada desde la 0.2.0 lleva dos firmas: la
atestación de PyPI (PEP 740) y la procedencia SLSA de GitHub.

!!! note "Requisitos"

    - [uv](https://docs.astral.sh/uv/) para correr `pip` y `pypi-attestations`
      sin instalarlos.
    - [GitHub CLI](https://cli.github.com/) con sesión iniciada
      (`gh auth status`) para el paso 3. Probado con la versión 2.102.0.

Los ejemplos usan la 0.2.0 de `abitechdev-devkit`. Para otra versión o
para `abitechdev-devkit-pack` y `abitechdev-devkit-vscode`, cambie el nombre
y el número.

## 1. Descargar la versión de PyPI

Baje el wheel y el código fuente sin instalarlos:

```bash
uvx pip download --quiet --no-deps --dest dist abitechdev-devkit==0.2.0
uvx pip download --quiet --no-deps --no-binary :all: --dest dist abitechdev-devkit==0.2.0
```

`dist/` queda con `abitechdev_devkit-0.2.0-py3-none-any.whl` y
`abitechdev_devkit-0.2.0.tar.gz`.

## 2. Verificar la atestación de PyPI

PyPI guarda, junto a cada archivo, la firma que hizo el flujo al subirlo.
`pypi-attestations` la descarga y comprueba que firmó este repositorio y
que coincide con el archivo local:

```bash
for archivo in dist/*; do
  uvx pypi-attestations==0.0.32 verify pypi \
    --repository https://github.com/abitech-dev/abitech-devkit-cli "$archivo"
done
```

```text title="Salida"
OK: abitechdev_devkit-0.2.0-py3-none-any.whl
OK: abitechdev_devkit-0.2.0.tar.gz
```

## 3. Verificar la procedencia de GitHub

La procedencia SLSA dice qué flujo, qué rama y qué commit construyeron el
archivo. `--signer-workflow` exige que sea `release.yml`:

```bash
for archivo in dist/*; do
  gh attestation verify "$archivo" \
    --repo abitech-dev/abitech-devkit-cli \
    --signer-workflow abitech-dev/abitech-devkit-cli/.github/workflows/release.yml
done
```

Cada archivo termina con:

```text title="Salida"
✓ Verification succeeded!

The following 1 attestation matched the policy criteria

- Attestation #1
  - Build repo:..... abitech-dev/abitech-devkit-cli
  - Build workflow:. .github/workflows/release.yml@refs/heads/main
  - Signer repo:.... abitech-dev/abitech-devkit-cli
  - Signer workflow: .github/workflows/release.yml@refs/heads/main
```

Con `--format json`, `sourceRepositoryDigest` da el commit exacto y
`runInvocationURI` la ejecución de Actions que lo construyó.

## 4. Revisar el SBOM

El release de GitHub trae el SBOM en CycloneDX, con lo que instala la
versión:

```bash
gh release download v0.2.0 --repo abitech-dev/abitech-devkit-cli --pattern "*.cdx.json"
uv run --no-project python -c "import json; print(*[c['name'] + ' ' + c['version'] for c in json.load(open('abitech-devkit-0.2.0.cdx.json', encoding='utf-8'))['components']], sep='\n')"
```

```text title="Salida"
abitechdev-devkit 0.2.0
abitechdev-devkit-pack 0.2.0
abitechdev-devkit-vscode 0.2.0
pip 26.2.2
```

El motor no depende de paquetes de terceros en ejecución; `pip` es el del
entorno donde se generó el SBOM.

## Problemas frecuentes

| Síntoma | Causa | Solución |
| --- | --- | --- |
| `provenance was signed by repository "abitech-dev/abitech-devkit-cli", expected …` | `--repository` apunta a otro repositorio | Use `https://github.com/abitech-dev/abitech-devkit-cli` |
| `subject does not match distribution digest` | El archivo local no es el que se subió a PyPI | Descárguelo de nuevo y no lo instale hasta que pase |
| `HTTP 404: Not Found` en `gh attestation verify` | Ningún archivo firmado por `release.yml` tiene ese contenido, porque se alteró o salió de otro lado | Descárguelo de nuevo de PyPI y no lo instale hasta que pase |
| `To get started with GitHub CLI, please run: gh auth login` | `gh` sin sesión | `gh auth login` con cualquier cuenta de GitHub |
