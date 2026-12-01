import math

class Vector:
    def __init__(self,x,y=None):
        if isinstance(x, tuple):
            self.x, self.y = x
        else:
            self.x = x
            self.y = y

    def __str__(self):
        return f"({self.x},{self.y})"

    def __repr__(self):
        return f"({self.x}, {self.y})"

    def __add__(self, other):
                return Vector(
                    self.x + other.x,
                    self.y + other.y
                )
    
    def __sub__(self, other):
        return Vector(
            self.x - other.x,
            self.y - other.y
        )

    def __mul__(self, a):
         return Vector(
              a * self.x,
              a * self.y 
         )

    def __truediv__(self, a):
         if a == 0:
            raise ZeroDivisionError("Divisão por zero.")
         return Vector(
              self.x/a,
              self.y/a 
         )

    def get_tuple(self):
        return (self.x,self.y)
    @property
    def magnitude(self):
         return math.hypot(self.x, self.y)
    
    def normalize (self):
        if self.magnitude == 0:
            raise ValueError("Não é possível normalizar um vetor nulo.")
        
        dx = self.x/self.magnitude
        dy = self.y/self.magnitude
        return Vector(dx,dy)

    def distance(self, other):
        v = other - self 
        return v.magnitude
    
    def distance_vector(self, other):
        return other - self 

    def dot(self, other): 
     return( (self.x * other.x) + (self.y * other.y))

    def angle(self, other):
        down = self.magnitude() * other.magnitude()
        if down == 0:
            raise ValueError("Não existe ângulo definido para um vetor nulo.")
        cosine = self.dot(other) / down
        # Evita erros de precisão numérica.
        cosine = max(-1, min(1, cosine))
        radians = math.acos(cosine)
        return math.degrees(radians)
        