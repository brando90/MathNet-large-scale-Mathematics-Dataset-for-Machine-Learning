"""Study 06 (a): strict rule-based grader, independent of every LLM.
strict_final(response, finish): text after the LAST 'Final answer:' (colon required) of the visible answer (after the last </think>; a response cut at the token limit has none), FIRST LINE ONLY, markdown stripped; it must contain a digit.
rule_ok(question, reference, response, finish) -> True / False / None (abstain):
  abstain when the reference is symbolic (sqrt, pi, trig/log/exp calls, '**', Rational, atan...) or has no answer number;
  answer numbers A = numbers of the reference that are not numbers of the question (np.intN/floatN artefacts removed);
  correct iff every number of A occurs (within 1% relative) among the numbers of the final line (thousands commas removed; 'times 10^k' and 'x10^k' read as scientific notation; 'a/b' and frac{a}{b} also added as a decimal)."""
import re
NUM = re.compile(r'-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?')
SYMB = re.compile(r'sqrt|\bpi\b|sin\(|cos\(|tan\(|log\(|exp\(|\*\*|Rational|\boo\b|atan|asin|acos|\bI\b')
def strict_final(resp, finish='stop'):
    if '</think>' in resp: resp = resp.rsplit('</think>', 1)[1]
    elif finish == 'length': return None
    m = list(re.finditer(r'final answer\s*:\s*', resp, re.I))
    if not m: return None
    line = resp[m[-1].end():].split('\n')[0].strip().strip('*\x60 $').strip()
    return line if re.search(r'\d', line) else None
def line_numbers(s):
    s = s.replace('\u2212', '-'); s = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', s)
    s = re.sub(r'\s*(?:\\times|\u00d7|x|\*)\s*10\s*\^\s*\{?\s*(-?\d+)\s*\}?', r'e\1', s)
    out = [float(x) for x in NUM.findall(s)]
    for a, b in re.findall(r'\\frac\{\s*(-?\d+(?:\.\d+)?)\s*\}\{\s*(-?\d+(?:\.\d+)?)\s*\}', s) + re.findall(r'(-?\d+(?:\.\d+)?)\s*/\s*(-?\d+(?:\.\d+)?)', s):
        if float(b) != 0: out.append(float(a) / float(b))
    return out
def answer_numbers(question, reference):
    ref = re.sub(r'(?:np|numpy)\.(?:u?int|float)\d+', '', str(reference))
    q = [float(x) for x in NUM.findall(question)]
    return [float(x) for x in NUM.findall(ref) if not any(abs(float(x) - y) <= 1e-9 * max(1.0, abs(y)) for y in q)]
def rule_ok(question, reference, response, finish='stop'):
    if SYMB.search(str(reference)): return None
    A = answer_numbers(question, reference)
    if not A: return None
    f = strict_final(response, finish)
    if f is None: return False
    fn = line_numbers(f)
    return all(any(abs(x - y) <= 0.01 * abs(y) + 1e-9 for x in fn) for y in A)
