# Verificar una versión

Para quien quiere comprobar que lo instalado salió de este repositorio,
sin cambios en el camino. Al terminar, habrá verificado las dos firmas de
una versión y revisado su SBOM.

Cada versión publicada desde la 0.2.0 lleva la atestación de PyPI
(PEP 740) y la procedencia SLSA de GitHub.

Requiere [uv](https://docs.astral.sh/uv/) y, para el paso 3,
[GitHub CLI](https://cli.github.com/) con sesión iniciada. Se probó con
`gh` 2.102.0.

Los ejemplos usan la 0.10.6 de `abitechdev-devkit`, con su salida real. Para otra versión o
para `abitechdev-devkit-pack`, cambie el nombre y el número.

1. [Descargar la versión de PyPI](#descargar-la-versión-de-pypi)
2. [Verificar la atestación de PyPI](#verificar-la-atestación-de-pypi)
3. [Verificar la procedencia de GitHub](#verificar-la-procedencia-de-github)
4. [Revisar el SBOM](#revisar-el-sbom)

<div class="dk-etapa" markdown>

## Descargar la versión de PyPI

Al terminar este paso, tendrá en `dist/` el wheel y el código fuente, sin
instalarlos.

```bash
uvx pip download --quiet --no-deps --dest dist abitechdev-devkit==0.10.6
uvx pip download --quiet --no-deps --no-binary :all: --dest dist abitechdev-devkit==0.10.6
```

Debería ver en `dist/` estos dos archivos:

```text
abitechdev_devkit-0.10.6-py3-none-any.whl
abitechdev_devkit-0.10.6.tar.gz
```

</div>

<div class="dk-etapa" markdown>

## Verificar la atestación de PyPI

Al terminar este paso, sabrá que cada archivo lo firmó este repositorio al
subirlo a PyPI.

`pypi-attestations` descarga la firma que PyPI guarda junto a cada archivo
y la compara con el archivo local.

```bash
for archivo in dist/*; do
  uvx pypi-attestations==0.0.32 verify pypi \
    --repository https://github.com/abitech-dev/abitech-devkit-cli "$archivo"
done
```

Debería ver:

```text
OK: abitechdev_devkit-0.10.6-py3-none-any.whl
OK: abitechdev_devkit-0.10.6.tar.gz
```

</div>

<div class="dk-etapa" markdown>

## Verificar la procedencia de GitHub

Al terminar este paso, sabrá qué flujo, qué rama y qué commit construyeron
cada archivo.

`--signer-workflow` exige que el flujo sea `release.yml`.

```bash
for archivo in dist/*; do
  gh attestation verify "$archivo" \
    --repo abitech-dev/abitech-devkit-cli \
    --signer-workflow abitech-dev/abitech-devkit-cli/.github/workflows/release.yml
done
```

Debería ver, por cada archivo y en una terminal:

```text
✓ Verification succeeded!
```

Fuera de una terminal, `gh` no imprime nada y sale con 0.

??? detalle "Salida completa"

    ```text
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

</div>

<div class="dk-etapa" markdown>

## Revisar el SBOM

Al terminar este paso, sabrá qué paquetes instala la versión.

El release de GitHub trae el SBOM en CycloneDX.

```bash
gh release download v0.10.6 --repo abitech-dev/abitech-devkit-cli --pattern "*.cdx.json"
uv run --no-project python -c "import json; print(*[c['name'] + ' ' + c['version'] for c in json.load(open('abitech-devkit-0.10.6.cdx.json', encoding='utf-8'))['components']], sep='\n')"
```

Debería ver:

```text
abitechdev-devkit 0.10.6
abitechdev-devkit-pack 0.10.6
abitechdev-devkit-vscode 0.10.6
pip 26.2.2
```

`abitechdev-devkit-vscode` trae los perfiles de VS Code. La versión
siguiente a la 0.10.6 deja de publicarlo.

El motor no depende de paquetes de terceros en ejecución. `pip` es el del
entorno donde se generó el SBOM.

</div>

## Problemas frecuentes

| Síntoma | Causa | Solución |
| --- | --- | --- |
| `provenance was signed by repository "abitech-dev/abitech-devkit-cli", expected …` | `--repository` apunta a otro repositorio | Use `https://github.com/abitech-dev/abitech-devkit-cli` |
| `subject does not match distribution digest` | El archivo local no es el que se subió a PyPI | Descárguelo de nuevo y no lo instale hasta que pase |
| `HTTP 404: Not Found` en `gh attestation verify` | Ningún archivo firmado por `release.yml` tiene ese contenido, porque se alteró o salió de otro lado | Descárguelo de nuevo de PyPI y no lo instale hasta que pase |
| `To get started with GitHub CLI, please run: gh auth login` | `gh` sin sesión | `gh auth login` con cualquier cuenta de GitHub |

## Siguiente paso

- [Antes de adoptarlo](../explicacion/antes-de-adoptar.md#es-confiable),
  con el resto de las garantías.
- [Contratos](../referencia/contratos.md), si va a publicar su propio pack.
