# Gerador e Visualizador de Perlin Noise 2D

Implementação em Python e pygame-ce do algoritmo de **Perlin Noise 2D** desenvolvido por Ken Perlin. Além de gerar a textura procedural em escala de cinza, o projeto sobrepõe visualmente a grade cartesiana, os vértices de controle e os vetores gradiente unitários responsáveis pela formação do relevo.

---

## Estrutura do Projeto

* **`main.py`**: Responsável pela janela gráfica, renderização da grade, desenho vetorial das setas de gradiente e rasterização da superfície de ruído pixel a pixel.
* **`gradient.py`**: Contém o núcleo matemático do algoritmo — geração de gradientes, busca de vizinhos na grade, produto escalar, curva de suavização (*fade*) e interpolação bilinear.
* **`vector.py`**: Classe auxiliar de álgebra linear 2D (`Vector`) com suporte a subtração de vetores e produto escalar (`dot`).

---

## Como Executar

### Pré-requisitos

* Python 3.10 ou superior
* Biblioteca `pygame-ce`

### Instalação e Execução

```bash
pip install pygame-ce
python main.py

```

---

## Fundamentos Matemáticos

O Perlin Noise não gera valores aleatórios independentes por pixel (o que produziria ruído branco). Em vez disso, ele atribui **direções aleatórias** aos vértices de uma grade fixa e calcula a influência dessas direções sobre cada ponto interno da célula.

### 1. Mapeamento de Espaço e Localização na Grade

A tela de pixels é dividida em uma grade regular de células quadradas de tamanho $S$ (`GRID_SIZE`). Para qualquer pixel na posição $(p_x, p_y)$, convertemos suas coordenadas para o espaço da grade:

$$x = \frac{p_x}{S}, \qquad y = \frac{p_y}{S}$$

Como cada célula da grade tem lado unitário igual a $1$, os índices inteiros dos quatro vértices que cercam o ponto $\vec{p} = (x, y)$ são obtidos pela função piso ($\lfloor \cdot \rfloor$):

$$c_0 = \lfloor x \rfloor, \qquad r_0 = \lfloor y \rfloor$$

$$c_1 = c_0 + 1, \qquad r_1 = r_0 + 1$$

Isso define os 4 cantos da célula:

* **Topo-Esquerda:** $\vec{C}_{00} = (c_0, r_0)$
* **Topo-Direita:** $\vec{C}_{10} = (c_1, r_0)$
* **Base-Esquerda:** $\vec{C}_{01} = (c_0, r_1)$
* **Base-Direita:** $\vec{C}_{11} = (c_1, r_1)$

A posição relativa local $(\Delta x, \Delta y) \in [0, 1)^2$ dentro da célula é dada por:

$$\Delta x = x - c_0, \qquad \Delta y = y - r_0$$

---

### 2. Vetores Gradiente Unitários (`get_gradient_vector`)

Em cada interseção $(c, r)$ da grade, sorteia-se um ângulo uniforme $\theta \sim \mathcal{U}(0, 2\pi)$ para construir um vetor gradiente de norma unitária ($\Vert{}\vec{g}\Vert{} = 1$):

$$\vec{g} = \begin{pmatrix} \cos\theta \\ \sin\theta \end{pmatrix}$$

Sortear o ângulo diretamente garante distribuição isotrópica (sem viés direcional nas diagonais do quadrado). Como a grade é armazenada em um vetor unidimensional de largura $W$ e altura $H$, o acesso periódico é feito por aritmética modular:

$$\text{índice}(r, c) = (r \bmod H) \cdot W + (c \bmod W)$$

---

### 3. Vetores de Distância e Produto Escalar (`evaluate_noise`)

Para cada um dos quatro cantos $\vec{C}_{ij}$, calcula-se o **vetor deslocamento** que parte do canto até o ponto avaliado $\vec{p}$:

$$\vec{d}_{ij} = \vec{p} - \vec{C}_{ij}$$

Em seguida, calcula-se o **produto escalar** (*dot product*) entre o vetor gradiente $\vec{g}_{ij}$ do canto e o vetor deslocamento $\vec{d}_{ij}$:

$$s_{ij} = \vec{g}_{ij} \cdot \vec{d}_{ij} = g_{x} d_{x} + g_{y} d_{y} = \Vert{}\vec{g}_{ij}\Vert{} \Vert{}\vec{d}_{ij}\Vert{} \cos\alpha$$

Onde $\alpha$ é o ângulo entre a seta do gradiente e a direção do pixel:

| Relação Geométrica | Ângulo $\alpha$ | Valor de $s_{ij}$ | Efeito Visual |
| --- | --- | --- | --- |
| Seta aponta **para** o pixel | $\alpha = 0^\circ$ | Positivo ($\cos 0^\circ = 1$) | Região **clara** |
| Seta é **perpendicular** ao pixel | $\alpha = 90^\circ$ | Zero ($\cos 90^\circ = 0$) | Tom **neutro (cinza médio)** |
| Seta aponta **para longe** do pixel | $\alpha = 180^\circ$ | Negativo ($\cos 180^\circ = -1$) | Região **escura** |

Nos próprios vértices da grade ($\vec{p} = \vec{C}_{ij}$), o vetor distância é nulo ($\vec{d}_{ij} = \vec{0}$), forçando o ruído a cruzar o valor exato $0$ em todos os pontos roxos.

---

### 4. Curva de Suavização (`fade`)

Uma interpolação puramente linear entre células deixaria vincos visíveis nas bordas da grade, pois a derivada mudaria abruptamente ao cruzar de uma célula para a vizinha. Para eliminar essas marcas, as coordenadas locais $\Delta x$ e $\Delta y$ passam pela função polinomial quíntica de Perlin:

$$f(t) = 6t^5 - 15t^4 + 10t^3$$

Calculando suas derivadas de primeira e segunda ordem:

$$f'(t) = 30t^4 - 60t^3 + 30t^2 = 30t^2(t - 1)^2$$

$$f''(t) = 120t^3 - 180t^2 + 60t = 60t(t - 1)(2t - 1)$$

Nos extremos da célula ($t = 0$ e $t = 1$), temos:

$$f(0) = 0, \quad f(1) = 1$$

$$f'(0) = f'(1) = 0 \qquad \text{e} \qquad f''(0) = f''(1) = 0$$

Isso garante **continuidade $C^2$** (tanto a inclinação quanto a curvatura são nulas nas bordas), tornando imperceptível a transição entre células adjacentes. Os pesos suavizados são:

$$u = f(\Delta x), \qquad v = f(\Delta y)$$

---

### 5. Interpolação Bilinear (`lerp`)

Com os quatro produtos escalares ($s_{00}, s_{10}, s_{01}, s_{11}$) e os pesos suavizados ($u, v$), realiza-se uma interpolação linear em duas etapas:

$$\text{lerp}(a, b, t) = a + t(b - a)$$

1. **Interpolação horizontal** (arestas superior e inferior):

$$n_{\text{top}} = \text{lerp}(s_{00}, s_{10}, u)$$


$$n_{\text{bottom}} = \text{lerp}(s_{01}, s_{11}, u)$$


2. **Interpolação vertical** (entre os dois resultados horizontais):

$$N(x, y) = \text{lerp}(n_{\text{top}}, n_{\text{bottom}}, v)$$



---

### 6. Normalização para Escala de Cinza (`create_noise_surface`)

Em 2D, o maior produto escalar possível ocorre no centro de uma célula ($\Delta x = 0.5, \Delta y = 0.5$), onde a distância até o canto é $\frac{\sqrt{2}}{2} \approx 0.7071$. Assim, a amplitude teórica do ruído é:

$$N(x, y) \in \left[-\frac{\sqrt{2}}{2},\; \frac{\sqrt{2}}{2}\right] \approx [-0.707,\; 0.707]$$

Para converter esse intervalo contínuo em intensidade de pixel $I \in [0, 255]$:

$$I = \text{clamp}\left(\left\lfloor \frac{N(x, y) + 0.7}{1.4} \times 255 \right\rfloor,\; 0,\; 255\right)$$

---
### 7. Álgebra Vetorial 2D (`vector.py`)

O arquivo `vector.py` implementa a classe `Vector`, responsável por representar pontos e vetores no plano euclidiano $\mathbb{R}^2$, definindo as operações algébricas e geométricas utilizadas pelo algoritmo de Perlin Noise.

#### Representação e Operações Básicas

Um vetor $\vec{v} \in \mathbb{R}^2$ é definido por suas duas componentes cartesianas:

$$\vec{v} = \begin{pmatrix} x \\ y \end{pmatrix}$$

Dados dois vetores $\vec{u} = (x_1, y_1)$ e $\vec{v} = (x_2, y_2)$ e um escalar $\alpha \in \mathbb{R}$:

| Método / Operador | Expressão Matemática | Descrição |
| --- | --- | --- |
| `__add__` (`u + v`) | $(x_1 + x_2,\; y_1 + y_2)$ | Soma componente a componente. |
| `__sub__` (`u - v`) | $(x_1 - x_2,\; y_1 - y_2)$ | Subtração vetorial; usada para obter o vetor deslocamento $\vec{p} - \vec{C}_{ij}$. |
| `__mul__` (`v * a`) | $(\alpha x_1,\; \alpha y_1)$ | Escalonamento homogêneo do vetor por um fator $\alpha$. |
| `__truediv__` (`v / a`) | $\left(\frac{x_1}{\alpha},\; \frac{y_1}{\alpha}\right), \quad \alpha \neq 0$ | Divisão por escalar (lança `ZeroDivisionError` se $\alpha = 0$). |
| `get_tuple()` | $(x_1, y_1)$ | Converte as componentes para uma tupla imutável compatível com o Pygame. |

---

#### Norma Euclidiana e Normalização

* **`magnitude` (Propriedade):** Calcula o comprimento (norma euclidiana $L^2$) do vetor por meio de `math.hypot`, que evita *overflow* e *underflow* numérico:

$$\Vert{}\vec{v}\Vert{} = \sqrt{x^2 + y^2}$$


* **`normalize()`:** Retorna o versor $\hat{v}$ (vetor unitário de comprimento $1$ que preserva a direção e o sentido originais), desde que $\Vert{}\vec{v}\Vert{} \neq 0$:

$$\hat{v} = \frac{\vec{v}}{\Vert{}\vec{v}\Vert{}} = \left(\frac{x}{\Vert{}\vec{v}\Vert{}},\; \frac{y}{\Vert{}\vec{v}\Vert{}}\right)$$



---

#### Distância e Produto Escalar

* **`distance_vector(other)`:** Retorna o vetor deslocamento que parte de $\vec{u}$ até $\vec{v}$:

$$\vec{d} = \vec{v} - \vec{u} = (x_2 - x_1,\; y_2 - y_1)$$


* **`distance(other)`:** Calcula a distância euclidiana escalar entre dois pontos no plano:

$$d(\vec{u}, \vec{v}) = \Vert{}\vec{v} - \vec{u}\Vert{} = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}$$


* **`dot(other)`:** Calcula o produto escalar (*dot product*) utilizado na projeção dos gradientes do Perlin Noise:

$$\vec{u} \cdot \vec{v} = x_1 x_2 + y_1 y_2$$



---

#### Ângulo entre Vetores (`angle`)

Calcula o menor ângulo $\theta \in [0^\circ, 180^\circ]$ formado entre dois vetores não nulos a partir da definição geométrica do produto escalar:

$$\vec{u} \cdot \vec{v} = \Vert{}\vec{u}\Vert{} \Vert{}\vec{v}\Vert{} \cos\theta \implies \theta = \arccos\left(\text{clamp}\left(\frac{\vec{u} \cdot \vec{v}}{\Vert{}\vec{u}\Vert{} \Vert{}\vec{v}\Vert{}},\; -1,\; 1\right)\right)$$

A função `clamp` restringe o quociente ao intervalo $[-1, 1]$ antes de aplicar $\arccos$, evitando erros de domínio (`ValueError`) causados por imprecisões de ponto flutuante (como $1.0000000000000002$). O resultado em radianos é convertido para graus via `math.degrees`.

> **Nota técnica:** No método `angle`, `self.magnitude` e `other.magnitude` estão decorados com `@property` e devem ser acessados sem parênteses (`self.magnitude * other.magnitude` em vez de `self.magnitude() * other.magnitude()`), caso contrário ocorrerá `TypeError: 'float' object is not callable`.

## Guia Visual da Interface

Ao executar `main.py`, a janela exibe três camadas sobrepostas:

1. **Fundo em tons de cinza:** O campo escalar contínuo resultante de $N(x, y)$.
2. **Linhas cinzas e pontos roxos:** As fronteiras das células e os vértices inteiros $(c, r)$ onde o valor do ruído é sempre neutro ($N = 0$).
3. **Setas vermelhas:** Os vetores gradiente $\vec{g}$ de cada vértice. Observe como o brilho aumenta imediatamente na direção para onde cada seta aponta e escurece na direção oposta.
