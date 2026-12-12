import random
import math

n = 10000

FPS = 60

#zeros and ones are used in the math paper to mean false and true, but I will use False and True in the code for clarity

Default = "Idle"
Hitstun = "Hurt"
Walk = ["Forward", "Backward"]
Atk = ["Light", "Medium", "Heavy"]
AtkState = ["Startup", "Active", "Endlag", "None"]
Grab = "Grab"
Getup = "Getup"
Knockdown = "Knockdown"
Block = "Block"

S = [Default, Hitstun] + Walk + Atk + [Grab, Getup, Knockdown, Block]

Y = [Default] + [Block] + Walk + Atk + [Grab]

b = random.uniform(1, 10)

THETA = random.uniform(0, 0.25)

LIST = [1, 2, 3, 4, 5, 6, 7, 8]

global converged
converged = False

class D:
    def __init__(self, x: float, s: str, a: str, k: int, w: bool, m: list[str], phat: list[float], bigp: list[tuple[float, float]], t1: int, newD: D | None):
        def reaction(G: D) -> float:
            def helper(i: int) -> list[float]:
                if i < 8 and len(G.bigp) > 0:
                    return [random.uniform(G.bigp[i][0], G.bigp[i][1])] + helper(i + 1)
                else:
                    return []
            def helpertwo(i: int, acc: list[float]) -> float:
                if i < 8 and len(acc) > 0:
                    return acc[i] * math.log((1/acc[i] + 1), 2) + helpertwo(i + 1, acc)
                else:
                    return 0
            return (1/FPS) * b * helpertwo(0, helper(0))
        self.x = x
        self.s = s
        self.a = a
        self.k = k
        self.w = w
        self.m = m
        self.phat = phat
        self.bigp = bigp
        self.RTime = reaction
        self.beta = [random.uniform(0, 2), random.uniform(0, 2)]
        self.t1 = t1
        self.newD = newD
    def __repr__(self):
        return f"Player: (x={self.x}, s='{self.s}', a='{self.a}', k={self.k}, w={self.w}, m={self.m}, phat={self.phat}, bigp={self.bigp}, t1={self.t1}, newD={self.newD})\n\n"
    

e, e0, e1, e4, e2, e3 = sorted(random.sample(range(1, math.floor((n + 1)/2.0)), 6))

LEG = e3 + e



class Hitbox:
    def __init__(self, P : D, G : D):
        if P.s == "Light" and P.x <= G.x:
            self.r1 = P.x
            self.r2 = P.x + e1
            self.k = self.g = False
        elif P.s == "Medium" and P.x <= G.x:
            self.r1 = P.x + e2
            self.r2 = P.x
            self.k = self.g = False
        elif P.s == "Heavy" and P.x <= G.x:
            self.r1 = P.x + e3
            self.r2 = P.x
            self.k = True
            self.g = False
        elif P.s == "Grab" and P.x <= G.x:
            self.r1 = P.x + e4
            self.r2 = P.x
            self.k = self.g = True
        elif P.s == "Light" and P.x > G.x:
            self.r1 = P.x
            self.r2 = P.x - e1
            self.k = self.g = False
        elif P.s == "Medium" and P.x > G.x:
            self.r1 = P.x + e2
            self.r2 = P.x
            self.k = self.g = False
        elif P.s == "Heavy" and P.x > G.x:
            self.r1 = P.x + e3
            self.r2 = P.x
            self.k = True
            self.g = False
        elif P.s == "Grab" and P.x > G.x:
            self.r1 = P.x + e4
            self.r2 = P.x
            self.k = self.g = True

def H(P: D, G: D):
    if P.s in Atk or P.s == "Grab" and P.a == "Active":
        Hitbox(P, G)
    else:
        return False

def Blocked(P: D, G: D):
    def helper():
        if (P.s in Atk or P.s == "Grab") and P.a == "Active":
            return Hitbox(P, G)
        else:
            return False
    h = helper()
    if h == False:
        return False
    in_range = (h.r1 <= G.x <= h.r2) or (h.r2 <= G.x <= h.r1)
    if (in_range and G.s != "Block" and P.k == False and P.s in Atk and P.a == "Active") or (in_range and h.g == True and G.s == "Block" and P.s == "Grab"):
        return False
    if (in_range and G.s == "Block" and P.k == False):
        return True

def Hurt(P: D, G: D):
    unable_to_act = (G.s == "Hurt" or G.s == "Knockdown" or G.s == "Getup")
    def helper():
        if (P.s in Atk or P.s == "Grab") and P.a == "Active":
            return Hitbox(P, G)
        else:
            return False
    def helper2(h: Hitbox):
        return (h.r1 <= G.x <= h.r2) or (h.r2 <= G.x <= h.r1)
    h = helper()
    if h == False:
        return False
    elif ((P.s == "Grab" and G.s in Atk) or (Blocked(P, G) == False and not unable_to_act)) and helper2(h):
        return True
    else: return False

Light = 5
Medium = 6
Heavy = 7

Stun = random.randint(10, 20)
Bstun = random.randint(1, 9)
Startup = random.randint(1, 20)
Active = random.randint(1, 20)
Endlag = random.randint(10, 20)

tf = max([x * Heavy for x in [Startup, Endlag, Active, Stun]]) / math.pow(10, -10)


def K(P : D, G : D, t: int) -> D:
    getup = D(P.x, "Getup", "None", P.k + 1, True, P.m, P.phat, P.bigp, t + ((t + 5) % 10), D(P.x, "Idle", "None", P.k, False, P.m, phatdef(P), responsedef(len(P.m), G.phat), 0, None))
    if G.s == "Heavy":
        return D(x = P.x, s = "Hurt", a = "None", k = P.k, w = False, m = P.m, phat = P.phat, bigp = responsedef(len(P.m), G.phat), t1 = Heavy * Stun, 
                 newD = D(P.x, "Knockdown", "None", P.k + 1, True, P.m, phatdef(P), responsedef(len(P.m), G.phat), t1 = t + 30, newD = getup))
    elif G.s == "Grab":
        return D(P.x, "Knockdown", "None", P.k + 1, True, P.m, phatdef(P), responsedef(len(P.m), G.phat), t1 = t + 30, 
                 newD = getup)
    elif G.s in ["Light", "Medium"]:
        return D(x = P.x, s = "Hurt", a = "None", k = P.k, w = True, m = P.m, phat = P.phat, bigp = responsedef(len(P.m), G.phat), t1 = Type(G.s) * Stun, 
                 newD = D(P.x, "Idle", "None", P.k, False, P.m, phatdef(P), responsedef(len(P.m), G.phat), 0, None))
    else: return P

def Knockdowns(P: D, G: D) -> D:
    return D(x = P.x, s = P.s, a = P.a, k = P.k + 1, w = P.w, m = P.m, phat = P.phat, bigp = responsedef(len(P.m), G.phat), t1 = 0, newD = None)

def Type(s: str):
    if s == "Light": return Light
    elif s == "Medium": return Medium
    elif s == "Heavy": return Heavy
    else: return 0

def Shift(P : D, G : D):
    if P.x <= G.x and not(P.x - e0 < 0):
        return -e0
    if P.x > G.x and not(P.x + e0 > n):
        return e0
    else: return 0

def Move(P : D, G : D):
    if (P.x <= G.x and P.s == "Forward") or (P.x > G.x and P.s == "Backward"):
        return e
    elif (P.x <= G.x and P.s == "Backward") or (P.x > G.x and P.s == "Forward"):
        return -e
    else: return 0

def drop(x: int):
    pass

def phatdef(P: D):
    counts = [P.m.count(x) for x in Y]
    N = len(P.m)

    if N == 0:
        return [1 / len(Y)] * len(Y)

    observed = [count / N for count in counts]
    unseen = [i for i, count in enumerate(counts) if count == 0]

    if not unseen:
        return observed

    remaining = 1.0 - sum(observed)
    share = remaining / len(unseen)

    result: list[float] = []
    for i, count in enumerate(counts):
        drop(i)
        if count == 0:
            result.append(share)
        else:
            result.append(count / N)

    return result

def responsedef(N: int, G7: list[float]) -> list[tuple[float, float]]:
    if len(G7) != len(Y):
        raise ValueError(f"expected {len(Y)} probabilities, got {len(G7)}")
    if N < 0:
        raise ValueError("sample size N cannot be negative")
    if any(probability < 0 for probability in G7):
        raise ValueError("probabilities cannot be negative")

    total = sum(G7)
    if total <= 0:
        raise ValueError("probabilities must have a positive sum")

    probabilities = [probability / total for probability in G7]
    if N == 0:
        return [(0.0, 1.0) for _ in probabilities]

    z = 1.96
    z_squared = z * z
    intervals: list[tuple[float, float]] = []
    for probability in probabilities:
        denominator = 1 + z_squared / N
        center = (probability + z_squared / (2 * N)) / denominator
        margin = (
            z
            * math.sqrt(
                probability * (1 - probability) / N
                + z_squared / (4 * N * N)
            )
            / denominator
        )
        intervals.append((max(0.0, center - margin), min(1.0, center + margin)))
    return intervals
def RT(G7: list[float], i: int) -> float:
    if i < 8:
        z = G7[i] * math.log(1/G7[i] + 1, 2)
        y = (b / FPS)
        return (y * z) + RT(G7, i + 1)
    else:
        return 0.0

def C1(P: D, G: D):
    return [1/(1 + math.exp(-1 * (Light * Startup - P.RTime(G)))) + 1/(1 + math.exp(-1 * (Light * Endlag - P.RTime(G)))),
            1/(1 + math.exp(-1 * (Medium * Startup - P.RTime(G)))) + 1/(1 + math.exp(-1 * (Medium * Endlag - P.RTime(G))))]

def C2(P: D, G: D):
    return 1/(1 + math.exp(-1 * (Heavy * Startup - P.RTime(G)))) + 1/(1 + math.exp(-1 * (Heavy * Endlag - P.RTime(G))))

def C3(P: D, G: D):
    return 1/(1 + math.exp(-1 * (Light * Startup - P.RTime(G)))) + 1/(1 + math.exp(-1 * (Heavy * Endlag - P.RTime(G))))

def TRisk(P: D, G: D):
  d = abs(P.x - G.x)
  C_1 = C1(P, G)
  C_2 = C2(P, G)
  C_3 = C3(P, G)

  # Clamp the exponent inputs BEFORE calling math.exp() to prevent crashes
  exp_raw = max(min(d - P.RTime(G), 700.0), -700.0)
  exp_walk = max(min(d - LEG, 700.0), -700.0)
  exp_walk2 = max(min(-1 * (d - LEG), 700.0), -700.0)

  safe = math.exp(exp_raw)
  safewalk = math.exp(exp_walk)
  safewalk2 = math.exp(exp_walk2)
  safesigmoid = 1 + math.exp(exp_walk2)

  return [
      1 / (1 + safe),
      1 / 4 * (1 / (1 + safewalk) + C_3 + 1),
      1 / (1 + safewalk2),
      1 / (safesigmoid),
      1 / 3 * (1 / (safesigmoid) + C_3),
      1 / 3 * (1 / (safesigmoid) + C_1[0]),
      1 / 3 * (1 / (safesigmoid) + C_1[1]),
      1 / 3 * (1 / (safesigmoid) + C_2),
  ]


def TReward(P: D, G: D):
  d = abs(P.x - G.x)
  C_1 = C1(P, G)
  C_2 = C2(P, G)
  C_3 = C3(P, G)

  # Clamp the exponent inputs BEFORE calling math.exp()
  exp_raw = max(min(d - P.RTime(G), 700.0), -700.0)
  exp_walk = max(min(d - LEG, 700.0), -700.0)
  exp_walk2 = max(min(-1 * (d - LEG), 700.0), -700.0)

  safe = math.exp(exp_raw)
  safewalk = math.exp(exp_walk)
  safewalk2 = math.exp(exp_walk2)
  safesigmoid = 1 + math.exp(exp_walk2)

  return [
      1 / (1 + safe),
      1 / 3 * (1 / (1 + safewalk2) + C_3),
      1 / (safesigmoid),
      1 / (1 + safewalk),
      1 / 4 * (1 / (safesigmoid) + C_3 + 1),
      1 / 4 * (1 / (safesigmoid) + C_1[0]),
      1 / 4 * (1 / (safesigmoid) + C_1[1]),
      1 / 4 * (1 / (safesigmoid) + C_2 + 1),
  ]

def Phase(P: D, G: D, t: int, record: list[D]) -> D:
    A = Action(P, G)
    finalcondition = ((G.s in Atk + ["Grab"]) and not(record[len(record) - 1].s in Atk or record[len(record) - 1].s == "Grab"))
    if P.newD != None and (t-P.t1) > 0:
        return P.newD
    def helper() -> list[str]:
        if not(G.s in Atk + ["Grab"]) or finalcondition or (G.s == "Block" and G.w == True and record[len(record) - 2].w == False):
            return P.m + [G.s]
        return P.m
    m = helper()
    if P.s in ["Hurt", "Knockdown", "Getup"] or Hurt(G, P): return K(P, G, t)
    if Blocked(G, P) == True:
        newP = D(P.x, "Block", "None", P.k, True, m, phatdef(P), responsedef(len(m), G.phat), t + (Bstun * Type(P.s)), D(P.x + Shift(P, G), "Block", "None", P.k, False, m, phatdef(P), responsedef(len(m), G.phat), 0, None))
        return newP
    if P.w == True and (A == "Idle" or A in Walk or A == "Block" or A in Atk or A == "Grab"):
        return P
    if A == "Idle" and P.w == False:
        return D(P.x, "Idle", "None", P.k, False, m, phatdef(P), responsedef(len(m), G.phat), 0, None)
    if A in Walk and P.w == False:
        return D(P.x + Move(P, G), A, "None", P.k, False, m, phatdef(P), responsedef(len(m), G.phat), 0, None)
    if A == "Block" and P.w == False:
        return D(P.x, "Block", "None", P.k, False, m, phatdef(P), responsedef(len(m), G.phat), 0, None)
    if A in Atk and P.w == False and P.a == "None" and P.s in [Default] + Walk:
        newP = D(P.x, A, "Startup", P.k, True, m, phatdef(P), responsedef(len(m), G.phat), t + (Startup * Type(A)), 
                 D(P.x, A, "Active", P.k, True, m, phatdef(P), responsedef(len(m), G.phat), t + (Startup * Type(A) + Active * Type(A)), 
                   D(P.x, A, "Endlag", P.k, True, m, phatdef(P), responsedef(len(m), G.phat), t + (Startup * Type(A) + Active * Type(A) + Endlag * Type(A)), 
                     D(P.x, "Idle", "None", P.k, False, m, phatdef(P), responsedef(len(m), G.phat), 0, None))))
        return newP
    if A == "Grab" and P.w == False and P.a == "None" and P.s in [Default] + Walk:
        newP = D(P.x, A, "Startup", P.k, True, m, phatdef(P), responsedef(len(m), G.phat), t + (Startup * Light), 
                 D(P.x, A, "Active", P.k, True, m, phatdef(P), responsedef(len(m), G.phat), t + (Startup * Light + Active * Light), 
                   D(P.x, A, "Endlag", P.k, True, m, phatdef(P), responsedef(len(m), G.phat), t + (Startup * Light + Active * Light + Endlag * Heavy), 
                     D(P.x, "Idle", "None", P.k, False, m, phatdef(P), responsedef(len(m), G.phat), 0, None))))
        return newP
    return D(P.x, "Idle", "None", P.k, False, m, phatdef(P), responsedef(len(m), G.phat), 0, None)
    


def Action(P: D, G: D) -> str:
    def helper(i: int) -> list[float]:
        if i < 8:
            responsei = responsedef(len(P.m), G.phat)[i]
            return [random.uniform(responsei[0], responsei[1])] + helper(i + 1)
        else:
            return []
    result = helper(0)
    point = [x / sum(result) for x in result]
    def helper2(i: int) -> list[float]:
        if i < 8:
            return [math.sqrt(
                math.pow((TRisk(P, G)[i]) + point[i] - P.beta[0], 2) +
                math.pow((TReward(P, G)[i]) + (1 - point[i]) - P.beta[1], 2)
                )] + helper2(i + 1)
        else:
            return []
    scores = helper2(0)
    return Y[scores.index(min(scores))]

def Game(p: D, g: D):
    Precord: list[D] = []
    Grecord: list[D] = []
    t = 0
    global converged
    while t < tf and p.k < 3 and g.k < 3 and not converged:
        Precord = (Precord + [p])[-3:]
        Grecord = (Grecord + [g])[-3:]

        p = Phase(p, g, t, Grecord)
        g = Phase(g, p, t, Precord)
        if len(p.m) > 0 and len(g.m) > 0:
            SE1 = [math.sqrt(((p.phat[i-1])*(1 - (p.phat[i-1])))/len(p.m)) for i in LIST]
            SE2 = [math.sqrt(((g.phat[i-1])*(1 - (g.phat[i-1])))/len(g.m)) for i in LIST]
            if (all(s < THETA for s in SE1) and all(s < THETA for s in SE2)) and not converged and len(p.m) > 30 and len(g.m) > 30:
                print("converged")
                print("frame of convergence: " + str(t))
                print("Player 1 at frame of convergence: " + p.__repr__())
                print("Player 2 at frame of convergence: " + g.__repr__())
                converged = True
        t = t + 1
filler = [0.125, 0.125, 0.125, 0.125, 0.125, 0.125, 0.125, 0.125]

p = D(n / 2 - LEG, "Idle", "None", 0, False, [], filler, [], 0, None)
g = D(n / 2 + LEG, "Idle", "None", 0, False, [], filler, [], 0, None)
print(THETA)
print(p)
print(g)
Game(p, g)