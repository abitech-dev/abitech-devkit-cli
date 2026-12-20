*[repositorio de configuración]: Repositorio de git con las reglas de una persona o un equipo y la lista de sus proyectos. No contiene código.
*[repositorios de configuración]: Repositorios de git con las reglas de una persona o un equipo y la lista de sus proyectos. No contienen código.
*[pack]: Paquete de Python con reglas ya escritas. El repositorio de configuración puede reemplazar cualquiera de sus archivos.
*[packs]: Paquetes de Python con reglas ya escritas. El repositorio de configuración puede reemplazar cualquiera de sus archivos.
*[perfil]: Lista con nombre de piezas de la biblioteca para un stack, como python-cli.
*[perfiles]: Listas con nombre de piezas de la biblioteca para un stack, como python-cli.
*[biblioteca]: Reglas y skills por tecnología o práctica, de las que cada proyecto elige.
*[destino]: Carpeta donde un agente lee sus instrucciones. Hay una global, como ~/.claude, y una por proyecto.
*[destinos]: Carpetas donde un agente lee sus instrucciones. Hay una global, como ~/.claude, y una por proyecto.
*[huella]: Hash de cada pieza que adoptó un proyecto, guardado en devkit.lock.
*[adaptador]: Parte del motor que escribe la configuración de un agente en su formato.
*[adaptadores]: Partes del motor que escriben la configuración de un agente en su formato.
*[espejo]: Otra carpeta global que recibe la misma base, como la de WSL.
*[espejos]: Otras carpetas globales que reciben la misma base, como la de WSL.
*[capa]: Cada fuente de archivos de una organización. Primero su repositorio de configuración y luego sus packs.
*[capas]: Las fuentes de archivos de una organización. Primero su repositorio de configuración y luego sus packs.
*[probador]: Script de la base que corre los casos de comportamiento de las reglas para devkit test.
*[modo privado]: Las reglas quedan fuera del git del proyecto.
*[modo compartido]: Las reglas se versionan en el git del proyecto.
*[familia]: Carpeta de la biblioteca que agrupa tecnologías afines, como backend.
*[base]: Reglas, skills y hooks que valen en todo proyecto. Llegan a ~/.claude y a cada proyecto compartido.
*[organización principal]: La primera organización que anota una máquina. Su base gana ante la de las demás.
*[motor]: El comando devkit, que no trae reglas propias.
