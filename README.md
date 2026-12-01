# Perlin Noise 2D & Geração Procedural de Topologia

Implementação do zero em Python do algoritmo de **Perlin Noise 2D**, inspirada nos estudos de *The Nature of Code*. O projeto explora desde a visualização didática dos vetores gradiente em uma grade cartesiana até a geração de relevos topológicos em 3D utilizando movimento browniano fracionário (fBm).

<p align="center">
  <img src="./topologia.gif" alt="Simulação de Topologia com Perlin Noise" width="680">
</p>

---

## O que este projeto faz

* **Motor de Ruído Próprio (`perlin_noise.py`):** Gera ruído coerente sem depender de bibliotecas prontas, implementando sorteio isotrópico de gradientes, produto escalar, curva de suavização quíntica (*fade*) e interpolação bilinear.
* **Álgebra Vetorial (`vector.py`):** Biblioteca 2D escrita do zero para manipulação de pontos, versores, normas euclidianas e projeções escalares.
* **Visualizador da Grade (`main.py`):** Interface interativa em Pygame que exibe o campo de ruído em escala de cinza sobreposto aos vértices da grade e às setas dos vetores gradiente.
* **Gerador Topológico Animado (`gerar_gif.py`):** Combina múltiplas oitavas de ruído (fBm) e projeção isométrica para renderizar a formação de uma montanha com curvas de nível e exportá-la em `.gif`.

---

## Estrutura do Repositório

```text
perlin_noise/
├── main.py          # Visualizador 2D da grade, setas gradiente e textura do ruído
├── gerar_gif.py     # Renderizador da animação topológica 3D (topologia.gif)
├── perlin_noise.py      # Núcleo matemático do Perlin Noise 2D
├── vector.py        # Classe de álgebra linear e operações vetoriais 2D
├── topologia.gif    # Animação gerada pelo algoritmo
├── MATEMATICA.md    # Documentação técnica e demonstrações matemáticas completas
└── README.md

```

---

## Como Executar

### Pré-requisitos

* Python 3.10+
* Bibliotecas `pygame-ce` e `pillow`

### Instalação

```bash
git clone [https://github.com/olvvgui/perlin_noise.git](https://github.com/olvvgui/perlin_noise.git)
cd perlin_noise
pip install pygame-ce pillow
```

### Rodando os scripts

* **Visualizar a grade 2D e os vetores gradiente:**
```bash
python main.py
```

* **Gerar uma nova animação topológica (topologia.gif):**

```bash
python gerar_gif.py
```

Toda a dedução das equações utilizadas neste código — incluindo o mapeamento de coordenadas da grade, o cálculo do produto escalar dos gradientes, a demonstração de continuidade $C^2$ da curva `fade`, a interpolação bilinear, a composição fractal (fBm) e a documentação da classe `Vector` — está detalhada na documentação técnica:

👉 **[Acessar a Documentação Matemática Completa (`MATEMATICA.md`)](/MATEMATICA.md)**


