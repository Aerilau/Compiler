import re

TOKEN_SPEC = [   # tokentype and their regex pattern
    ("NUMBER",   r'\d+'),
    ("IF", r'if'),  #these two must be before id or it would treat it as an id.
    ("ENDIF", r'endif'),   # skip spaces and tabs
    ("ID",       r'[A-Za-z_]\w*'),
    ("GT", r'>'),       # greater than
    ("LT", r'<'),       # less than
    ("EQ", r'=='),      # equality
    ("ASSIGN",   r'='),
    ("PLUS",     r'\+'),
    ("MINUS",    r'-'),
    ("MUL",      r'\*'),
    ("DIV",      r'/'),
    ("LPAREN",   r'\('),
    ("RPAREN",   r'\)'),
    ("SKIP",     r'[ \t]+'),
    ("COLON", r':')
    
]


parts = []

for name, pattern in TOKEN_SPEC:    # taking all the names and corresponding pattern and store it in a list as tuple
    parts.append(f"(?P<{name}>{pattern})")  #need to be in this formate to be read

token_regex = "|".join(parts)  #instead of comma, each tuple is seperated by |


def tokenize(code):
    tokens=[]
    for match in re.finditer(token_regex, code):  #check if any part of my code match with my regex patterns
        tokenType = match.lastgroup  #when there is a match, it checks the token type name
        value = match.group() #the actual value of the matched content
        if tokenType == "SKIP": #SKIP means white spaces or enter
            continue
        elif tokenType == "NUMBER":
            value = int(value) #change from string to int
        tokens.append((tokenType, value))

    return tokens




print("Enter your code (end with an empty line):")
lines = []
while True:
    line = input()
    if line.strip() == "":
        break
    lines.append(line)

code = "\n".join(lines)  # Combine all lines into a single string
print(tokenize(code))

#NONE OF THESE ARE CALLED YET, JUST DEFINITIONS

# AST node for numeric literals
class Number:
    def __init__(self, value):
        self.value = value  # store the numeric value in the object
    def __repr__(self):
        # return a readable string representation, e.g., Number(3)
        return f"Number({self.value})"


# AST node for variables
class Var:
    def __init__(self, name):
        self.name = name  # store the variable name in the object
    def __repr__(self):
        # return a readable string, e.g., Var(x)
        return f"Var({self.name})"


# AST node for binary operations like +, -, *, /
class BinOp:
    def __init__(self, left, op, right):
        self.left = left    # left-hand side node (Number or Var or another BinOp)
        self.op = op        # operator as a string ('+', '-', '*', '/')
        self.right = right  # right-hand side node
    def __repr__(self):
        # readable representation, e.g., BinOp(Number(3), +, Number(4))
        return f"BinOp({self.left}, {self.op}, {self.right})"


# AST node for assignment statements, e.g., x = 3 + 4
class Assign:
    def __init__(self, name, expr):
        self.name = name  # the variable being assigned to (string)
        self.expr = expr  # the expression assigned to it (Number, Var, or BinOp)
    def __repr__(self):
        # readable string, e.g., Assign(x, BinOp(Number(3), +, Number(4)))
        return f"Assign({self.name}, {self.expr})"
    
class IfStmt:
    def __init__(self, condition, body):
        self.condition = condition  # expression node
        self.body = body            # list of statements (AST nodes)
        
    def __repr__(self):
        return f"IfStmt(condition={self.condition}, body={self.body})"
    

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        # Look at the current token without consuming it
        return self.tokens[self.pos] if self.pos < len(self.tokens) else (None, None)

    def eat(self, tokenType):
        # Consume a token of the expected kind
        tok = self.peek()
        if tok[0] == tokenType:
            self.pos += 1
            return tok
        raise SyntaxError(f"Expected {tokenType}, got {tok}")
    

    def parse(self):
        statements = []
        while self.pos < len(self.tokens):
            statements.append(self.statement())
        return statements

    def statement(self):
        tok_type, tok_val = self.peek()
        
        
        
        if tok_type == "IF":
            self.eat("IF")
            condition = self.expr()
            self.eat("COLON")  # if you use ':' like Python
            body = []
            while self.pos < len(self.tokens) and self.peek()[0] != "ENDIF":
                body.append(self.statement())
            self.eat("ENDIF")  # marks end of if-block
            return IfStmt(condition, body)
        elif tok_type == "ID":
            # assignment
            name = self.eat("ID")[1]
            self.eat("ASSIGN")
            expr = self.expr()
            return Assign(name, expr)
    
    def expr(self):
        node = self.term()
        while self.peek()[0] in ("PLUS", "MINUS"):
            op = self.eat(self.peek()[0])[1]
            node = BinOp(node, op, self.term())
            #"""Example: a = 2 + 3 - 4

          #  term() → Number(2)

          ##  See + → eat it → term() → Number(3) → build BinOp(Number(2), '+', Number(3))

          ##  See - → eat it → term() → Number(4) → build BinOp(BinOp(Number(2), '+', Number(3)), '-', Number(4))

       #     Done."""
        # Handle comparisons here
        if self.peek()[0] in ("GT", "LT", "EQ"):
            op = self.eat(self.peek()[0])[1]  # '>', '<', '=='
            right = self.term()  # or expr()? term is safer for precedence
            node = BinOp(node, op, right)
        return node



    

    def term(self):
        node = self.factor()
        while self.peek()[0] in ("MUL", "DIV"):
            op = self.eat(self.peek()[0])[1] # look at the token at current position, and take the actual symbol * or /
            node = BinOp(node, op, self.factor())
        return node
    



    def factor(self):
        tok_type, tok_val = self.peek()
        if tok_type == "NUMBER":
            self.eat("NUMBER")
            return Number(tok_val)
        elif tok_type == "ID":
            self.eat("ID")
            return Var(tok_val)
        elif tok_type == "LPAREN":
            self.eat("LPAREN")
            node = self.expr()
            self.eat("RPAREN")
            return node
        else:
            raise SyntaxError(f"Unexpected token: {tok_type}")
    def if_statement(self):
        # Current token is IF
        self.eat("IF")
        
        # Parse the condition (anything that can be an expression)
        condition = self.expr()
        
        # Expect a colon after the condition
        self.eat("COLON")
        
        # Parse body statements until ENDIF
        body = []
        while self.pos < len(self.tokens) and self.peek()[0] != "ENDIF":
            body.append(self.statement())
        
        # Eat the ENDIF token
        self.eat("ENDIF")
        
        return IfStmt(condition, body)
        
tokens = []
for line in code.strip().splitlines():
    tokens.extend(tokenize(line))

parser = Parser(tokens)
ast = parser.parse()
print(ast)

def show_bnf(node, level=0):
    indent = "  " * level
    if isinstance(node, Number):
        print(f"{indent}factor → NUMBER({node.value})")
    elif isinstance(node, Var):
        print(f"{indent}factor → ID({node.name})")
    elif isinstance(node, BinOp):
        if node.op in ('+', '-'):
            print(f"{indent}expr → term {node.op} term")
        else:
            print(f"{indent}term → factor {node.op} factor")
        show_bnf(node.left, level+1)
        show_bnf(node.right, level+1)
    elif isinstance(node, Assign):
        print(f"{indent}statement → ID ASSIGN expr")
        print(f"{indent}ID({node.name})")
        show_bnf(node.expr, level+1)


#Evalutation



variables= {}


def eval_node(node, variables):
    if isinstance(node, Number):
        return node.value
    elif isinstance(node, Var):
        return variables[node.name]
    elif isinstance(node, BinOp):
        left = eval_node(node.left, variables)
        right = eval_node(node.right, variables)
        if node.op == '+':
            return left + right
        elif node.op == '-':
            return left - right
        elif node.op == '*':
            return left * right
        elif node.op == '/':
            return left / right
        elif node.op == '>':
            return left > right
        elif node.op == '<':
            return left < right
        elif node.op == '==':
            return left == right
    elif isinstance(node, Assign):
        value = eval_node(node.expr, variables)
        variables[node.name] = value
        return value
    elif isinstance(node, IfStmt):
        cond = eval_node(node.condition, variables)
        if cond:
            for stmt in node.body:
                eval_node(stmt, variables)

    

    
for statement in ast:
    print("BNF derivation:")
    show_bnf(statement)
    result = eval_node(statement, variables)
    print("Evaluation result:", result)

print("Variables:", variables)