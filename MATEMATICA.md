# Fundamentos Matemáticos e Arquitetura do Código

Este documento detalha o modelo matemático por trás da implementação do **Perlin Noise 2D**, da composição fractal de relevo e da biblioteca de álgebra vetorial do projeto.

---

## 1. Mapeamento de Espaço e Localização na Grade (`perlin_noise.py`)

Diferente do ruído branco (onde cada pixel recebe um valor aleatório independente), o Perlin Noise atribui **direções aleatórias** aos vértices de uma grade fixa e calcula a influência dessas direções sobre cada ponto interno da célula.

A tela de pixels é dividida em uma grade regular de células quadradas de lado $S$. Para qualquer pixel na posição $(p_x, p_y)$, suas coordenadas são convertidas para o espaço da grade:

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

## 2. Vetores Gradiente Unitários (`get_gradient_vector`)

Em cada interseção $(c, r)$ da grade, sorteia-se um ângulo uniforme $\theta \sim \mathcal{U}(0, 2\pi)$ para construir um vetor gradiente de norma unitária ($\|\vec{g}\| = 1$):

$$\vec{g} = \begin{pmatrix} \cos\theta \\ \sin\theta \end{pmatrix}$$

Sortear o ângulo diretamente garante distribuição isotrópica (sem viés direcional nas diagonais do quadrado). Como a grade é armazenada em um vetor unidimensional de largura $W$ e altura $H$, o acesso periódico é feito por aritmética modular:

$$\text{índice}(r, c) = (r \bmod H) \cdot W + (c \bmod W)$$

---

## 3. Vetores de Distância e Produto Escalar (`evaluate_noise`)

Para cada um dos quatro cantos $\vec{C}_{ij}$, calcula-se o **vetor deslocamento** que parte do canto até o ponto avaliado $\vec{p}$:

$$\vec{d}_{ij} = \vec{p} - \vec{C}_{ij}$$

Em seguida, calcula-se o **produto escalar** (*dot product*) entre o vetor gradiente $\vec{g}_{ij}$ do canto e o vetor deslocamento $\vec{d}_{ij}$:

$$s_{ij} = \vec{g}_{ij} \cdot \vec{d}_{ij} = g_{x} d_{x} + g_{y} d_{y} = \|\vec{g}_{ij}\| \|\vec{d}_{ij}\| \cos\alpha$$

Onde $\alpha$ é o ângulo entre a seta do gradiente e a direção do ponto avaliado:

| Relação Geométrica | Ângulo $\alpha$ | Valor de $s_{ij}$ | Efeito no Relevo / Cor |
| :--- | :--- | :--- | :--- |
| Seta aponta **para** o ponto | $\alpha = 0^\circ$ | Positivo ($\cos 0^\circ = 1$) | Elevação / Região **clara** |
| Seta é **perpendicular** ao ponto | $\alpha = 90^\circ$ | Zero ($\cos 90^\circ = 0$) | Nível neutro / **Cinza médio** |
| Seta aponta **para longe** do ponto | $\alpha = 180^\circ$ | Negativo ($\cos 180^\circ = -1$) | Depressão / Região **escura** |

Nos próprios vértices da grade ($\vec{p} = \vec{C}_{ij}$), o vetor distância é nulo ($\vec{d}_{ij} = \vec{0}$), forçando o ruído a cruzar o valor exato $0$ em todos os cruzamentos.

---

## 4. Curva de Suavização (`fade`)

Uma interpolação puramente linear entre células deixaria vincos visíveis nas bordas da grade, pois a derivada mudaria abruptamente ao cruzar de uma célula para a vizinha. Para eliminar essas descontinuidades, as coordenadas locais $\Delta x$ e $\Delta y$ passam pelo polinômio quíntico de Perlin:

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

## 5. Interpolação Bilinear (`lerp`)

Com os quatro produtos escalares ($s_{00}, s_{10}, s_{01}, s_{11}$) e os pesos suavizados ($u, v$), realiza-se uma interpolação linear em duas etapas:

$$\text{lerp}(a, b, t) = a + t(b - a)$$

1. **Interpolação horizontal** (arestas superior e inferior):
   $$n_{\text{top}} = \text{lerp}(s_{00}, s_{10}, u)$$
   $$n_{\text{bottom}} = \text{lerp}(s_{01}, s_{11}, u)$$

2. **Interpolação vertical** (entre os dois resultados horizontais):
   $$N(x, y) = \text{lerp}(n_{\text{top}}, n_{\text{bottom}}, v)$$

Em 2D, o maior produto escalar possível ocorre no centro de uma célula ($\Delta x = 0.5, \Delta y = 0.5$), onde a distância até o canto é $\frac{\sqrt{2}}{2} \approx 0.7071$, delimitando a amplitude teórica do ruído em:

$$N(x, y) \in \left[-\frac{\sqrt{2}}{2},\; \frac{\sqrt{2}}{2}\right] \approx [-0.707,\; 0.707]$$

---

## 6. Movimento Browniano Fracionário (`fbm_noise` em `gerar_gif.py`)

Para gerar detalhes topográficos naturais na animação 3D, somam-se múltiplas camadas (oitavas) do Perlin Noise em frequências crescentes e amplitudes decrescentes:

$$\text{fBm}(x, y) = \frac{\sum_{k=0}^{O - 1} A_k \cdot N(f_k x,\; f_k y)}{\sum_{k=0}^{O - 1} A_k}$$

Onde, a cada oitava $k$:
* **Frequência (lacunaridade):** $f_k = 2^k$ (aumenta o nível de detalhe fino)
* **Amplitude (persistência):** $A_k = 0.5^k$ (reduz o impacto das altas frequências na altitude geral)

A altitude final $Z(c, r)$ é modulada por uma máscara radial normalizada pela distância euclidiana ao centro da malha e projetada isometricamente no plano 2D da imagem.

---

## 7. Álgebra Vetorial 2D (`vector.py`)

O módulo `vector.py` define a classe `Vector` para representar pontos e vetores no espaço euclidiano $\mathbb{R}^2$:

$$\vec{v} = \begin{pmatrix} x \\ y \end{pmatrix}$$

### Operações Algébricas

Dados dois vetores $\vec{u} = (x_1, y_1)$ e $\vec{v} = (x_2, y_2)$ e um escalar $\alpha \in \mathbb{R}$:

| Método / Operador | Expressão Matemática | Descrição |
| :--- | :--- | :--- |
| `__add__` (`u + v`) | $(x_1 + x_2,\; y_1 + y_2)$ | Soma componente a componente. |
| `__sub__` (`u - v`) | $(x_1 - x_2,\; y_1 - y_2)$ | Subtração vetorial; calcula o vetor deslocamento $\vec{p} - \vec{C}_{ij}$. |
| `__mul__` (`v * a`) | $(\alpha x_1,\; \alpha y_1)$ | Multiplicação por escalar. |
| `__truediv__` (`v / a`) | $\left(\frac{x_1}{\alpha},\; \frac{y_1}{\alpha}\right), \quad \alpha \neq 0$ | Divisão por escalar (lança `ZeroDivisionError` se $\alpha = 0$). |
| `get_tuple()` | $(x_1, y_1)$ | Retorna uma tupla imutável para renderização gráfica. |

### Norma, Distância e Ângulo

* **`magnitude`:** Norma euclidiana $L^2$ calculada via `math.hypot` para estabilidade numérica:
  $$\|\vec{v}\| = \sqrt{x^2 + y^2}$$

* **`normalize()`:** Versor unitário $\hat{v}$ que preserva direção e sentido ($\|\vec{v}\| \neq 0$):
  $$\hat{v} = \frac{\vec{v}}{\|\vec{v}\|} = \left(\frac{x}{\|\vec{v}\|},\; \frac{y}{\|\vec{v}\|}\right)$$

* **`distance(other)`:** Distância euclidiana entre dois pontos no plano:
  $$d(\vec{u}, \vec{v}) = \|\vec{v} - \vec{u}\| = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}$$

* **`dot(other)`:** Produto escalar utilizado na projeção dos gradientes:
  $$\vec{u} \cdot \vec{v} = x_1 x_2 + y_1 y_2$$

* **`angle(other)`:** Menor ângulo $\theta \in [0^\circ, 180^\circ]$ entre dois vetores não nulos, com restrição de domínio (`clamp`) para evitar erros de precisão de ponto flutuante no $\arccos$:
  $$\theta = \arccos\left(\text{clamp}\left(\frac{\vec{u} \cdot \vec{v}}{\|\vec{u}\| \|\vec{v}\|},\; -1,\; 1\right)\right)$$

### 8. Renderização Topológica 3D e Animação (`gerar_gif.py`)

O script `gerar_gif.py` transforma o campo escalar contínuo do Perlin Noise 2D em uma malha topográfica tridimensional animada (`topologia.gif`), combinando composição fractal, projeção isométrica e renderização vetorial em memória via `Pillow`.

---

#### 1. Fractal Brownian Motion — fBm (`fbm_noise`)

Uma única camada de Perlin Noise produz superfícies excessivamente suaves, semelhantes a dunas arredondadas. Para simular irregularidades naturais de relevo, aplica-se o **Movimento Browniano Fracionário (fBm)**, que soma $O$ camadas (*oitavas*) do ruído base $N(x, y)$ em escalas progressivamente menores:

$$\text{fBm}(x, y) = \frac{\sum_{k=0}^{O - 1} A_k \cdot N(f_k x,\; f_k y)}{\sum_{k=0}^{O - 1} A_k}$$

A cada oitava $k \in \{0, 1, \dots, O - 1\}$, os parâmetros evoluem geometricamente:

* **Frequência (Lacunaridade = $2.0$):** $f_k = 2^k$ — dobra a densidade espacial do ruído a cada camada, adicionando microdetalhes e cristas rochosas.
* **Amplitude (Persistência = $0.5$):** $A_k = 0.5^k$ — reduz pela metade o peso vertical de cada nova camada para preservar a silhueta macroscópica do terreno.
* **Normalização:** A divisão pelo somatório das amplitudes ($\sum A_k$) mantém o resultado restrito ao intervalo aproximado $[-0.707, 0.707]$, independentemente do número de oitavas escolhido.

---

#### 2. Máscara Radial de Pico (`build_heightmap`)

Para isolar o relevo no centro da malha e evitar cortes abruptos nas bordas da grade $M \times M$ (`MESH_SIZE`), cada vértice $(c, r)$ é atenuado pela distância euclidiana normalizada até o centro $\left(\frac{M}{2}, \frac{M}{2}\right)$:

$$d(c, r) = \sqrt{\left(\frac{c - M/2}{M/2}\right)^2 + \left(\frac{r - M/2}{M/2}\right)^2}$$

$$\text{mask}(c, r) = \max\big(0,\; 1 - 0.85 \cdot d(c, r)\big)$$

A altitude máxima $Z_{\max}(c, r)$ de cada ponto da malha é então obtida deslocando o ruído para valores positivos e multiplicando-o pela escala vertical ($190$) e pela máscara:

$$Z_{\max}(c, r) = \max\Big(0,\; \big(\text{fBm}(0.065c,\; 0.065r) + 0.45\big) \cdot 190 \cdot \text{mask}(c, r)\Big)$$

---

#### 3. Rotação e Projeção Isométrica (`project_3d`)

Para exibir o relevo tridimensional $(x, y, z)$ em uma imagem 2D sem uso de bibliotecas 3D externas, o algoritmo aplica duas transformações geométricas em sequência (com coordenadas centradas na origem $x = c - \frac{M}{2}$ e $y = r - \frac{M}{2}$):

1. **Rotação planar no eixo $Z$ por um ângulo $\psi$:**

$$\begin{pmatrix} x' \\ y' \end{pmatrix} = \begin{pmatrix} \cos\psi & -\sin\psi \\ \sin\psi & \cos\psi \end{pmatrix} \begin{pmatrix} x \\ y \end{pmatrix}$$


2. **Projeção axonométrica (isométrica) na tela:**

$$p_x = \frac{W}{2} + 4.2(x' - y')$$


$$p_y = \frac{H}{2} + 2.1(x' + y') - z + 40$$


* O fator horizontal ($4.2$) é exatamente o dobro do fator vertical ($2.1$), mantendo a proporção clássica $2:1$ da perspectiva isométrica.
* A componente $-z$ desloca os vértices para cima na tela conforme a altitude aumenta (já que no sistema de coordenadas de imagem o eixo $Y$ cresce para baixo).



---

#### 4. Curvas de Nível e Hipsometria (`altitude_color`)

Cada segmento de reta entre dois vértices adjacentes $(x_1, y_1, z_1)$ e $(x_2, y_2, z_2)$ é classificado em duas etapas:

* **Detecção de isolinhas (curvas de nível):** Verifica se o segmento cruza algum múltiplo inteiro de $25$ unidades de altitude acima do nível da água ($\bar{z} > 8$):

$$\left\lfloor \frac{z_1}{25} \right\rfloor \neq \left\lfloor \frac{z_2}{25} \right\rfloor$$



Quando verdadeiro, a aresta é destacada em branco (`#FFFFFF`) com espessura dobrada (`width=2`), delineando o contorno topográfico do terreno.
* **Coloração hipsométrica:** Para os demais segmentos, a cor é atribuída conforme a altitude média $\bar{z} = \frac{z_1 + z_2}{2}$:

| Faixa de Altitude ($\bar{z}$) | Camada Topográfica | Cor RGB |
| --- | --- | --- |
| $\bar{z} < 8$ | Água / Base plana | `(25, 75, 130)` |
| $8 \le \bar{z} < 45$ | Vegetação / Encosta baixa | `(46, 139, 87)` |
| $45 \le \bar{z} < 95$ | Rocha / Encosta alta | `(120, 112, 102)` |
| $\bar{z} \ge 95$ | Pico nevado | `(240, 245, 255)` |

---

#### 5. Modulação Temporal e Renderização (`render_frames`)

A animação de $F$ frames (`FRAMES = 60`) é parametrizada por uma fase angular cíclica $\phi_f \in [0, 2\pi)$ para garantir um *loop* contínuo sem saltos entre o último e o primeiro quadro:

$$\phi_f = \frac{2\pi f}{F}, \qquad f \in \{0, 1, \dots, F - 1\}$$

* **Crescimento vertical suave (*ease-in-out*):**

$$g(f) = \frac{1 - \cos\phi_f}{2} \in [0, 1]$$



No frame $f = 0$, $g(0) = 0$ (plano totalmente liso); na metade da animação ($f = F/2$), $g(F/2) = 1$ (altitude máxima atingida); ao final, retorna suavemente a zero. A altitude instantânea de cada vértice é $z(c, r, f) = Z_{\max}(c, r) \cdot g(f)$.
* **Oscilação de câmera:**

$$\psi(f) = -0.35 + 0.25 \sin\phi_f$$


* **Oclusão (Algoritmo do Pintor):** As linhas da malha são iteradas sequencialmente de `row = 0` até `MESH_SIZE - 1` (do fundo para a frente da perspectiva). Dessa forma, as encostas frontais da montanha sobrescrevem automaticamente as linhas posteriores ocultas atrás dos picos.

Por fim, a lista de imagens PIL é serializada em um único arquivo `topologia.gif` com intervalo de $50\text{ ms}$ por quadro ($\approx 20\text{ FPS}$) e repetição infinita (`loop=0`).