use std::{env, fs, path::Path, process};

const MAGIC: &[u8; 8] = b"GRETBC01";

#[derive(Debug, Clone, PartialEq)]
enum Token {
    Ident(String), String(String), LBrace, RBrace, LParen, RParen, Semicolon, Eof,
}

#[derive(Debug, Clone, PartialEq)]
enum Instruction { Output(String) }

fn lex(source: &str) -> Result<Vec<Token>, String> {
    let mut chars = source.chars().peekable();
    let mut tokens = Vec::new();
    while let Some(&ch) = chars.peek() {
        if ch.is_whitespace() { chars.next(); continue; }
        match ch {
            '{' => { chars.next(); tokens.push(Token::LBrace); }
            '}' => { chars.next(); tokens.push(Token::RBrace); }
            '(' => { chars.next(); tokens.push(Token::LParen); }
            ')' => { chars.next(); tokens.push(Token::RParen); }
            ';' => { chars.next(); tokens.push(Token::Semicolon); }
            '"' => {
                chars.next();
                let mut value = String::new();
                let mut closed = false;
                while let Some(c) = chars.next() {
                    match c {
                        '"' => { closed = true; break; }
                        '\\' => {
                            let escaped = chars.next().ok_or("unfinished escape in string")?;
                            value.push(match escaped {
                                'n' => '\n', 'r' => '\r', 't' => '\t',
                                '"' => '"', '\\' => '\\',
                                other => return Err(format!("unsupported string escape: \\{}", other)),
                            });
                        }
                        other => value.push(other),
                    }
                }
                if !closed { return Err("unterminated string literal".into()); }
                tokens.push(Token::String(value));
            }
            c if c.is_ascii_alphabetic() || c == '_' => {
                let mut ident = String::new();
                while let Some(&c) = chars.peek() {
                    if c.is_ascii_alphanumeric() || c == '_' || c == '.' {
                        ident.push(c); chars.next();
                    } else { break; }
                }
                tokens.push(Token::Ident(ident));
            }
            other => return Err(format!("unexpected character: {:?}", other)),
        }
    }
    tokens.push(Token::Eof);
    Ok(tokens)
}

struct Parser { tokens: Vec<Token>, at: usize }
impl Parser {
    fn new(tokens: Vec<Token>) -> Self { Self { tokens, at: 0 } }
    fn peek(&self) -> &Token { &self.tokens[self.at] }
    fn take(&mut self) -> Token {
        let token = self.tokens[self.at].clone();
        self.at += 1;
        token
    }
    fn expect(&mut self, expected: Token, label: &str) -> Result<(), String> {
        let got = self.take();
        if got == expected { Ok(()) } else { Err(format!("expected {}, got {:?}", label, got)) }
    }
    fn parse(&mut self) -> Result<Vec<Instruction>, String> {
        self.expect(Token::Ident("void".into()), "'void'")?;
        self.expect(Token::LBrace, "'{'")?;
        let mut program = Vec::new();
        while *self.peek() != Token::RBrace {
            if *self.peek() == Token::Eof { return Err("missing closing '}'".into()); }
            let name = self.take();
            if name != Token::Ident("gret.use".into()) {
                return Err(format!("unknown command {:?}; only gret.use is defined", name));
            }
            self.expect(Token::LParen, "'('")?;
            let value = match self.take() {
                Token::String(s) => s,
                other => return Err(format!("gret.use expects a quoted string, got {:?}", other)),
            };
            self.expect(Token::RParen, "')'")?;
            if *self.peek() == Token::Semicolon { self.take(); }
            program.push(Instruction::Output(value));
        }
        self.take();
        if *self.peek() != Token::Eof { return Err("unexpected content after void block".into()); }
        Ok(program)
    }
}

fn parse_source(source: &str) -> Result<Vec<Instruction>, String> {
    Parser::new(lex(source)?).parse()
}

fn encode(program: &[Instruction]) -> Result<Vec<u8>, String> {
    let mut out = MAGIC.to_vec();
    for instruction in program {
        match instruction {
            Instruction::Output(value) => {
                let bytes = value.as_bytes();
                let len = u32::try_from(bytes.len()).map_err(|_| "string too large for Gret bytecode")?;
                out.push(1);
                out.extend_from_slice(&len.to_le_bytes());
                out.extend_from_slice(bytes);
            }
        }
    }
    out.push(0);
    Ok(out)
}

fn js_string(value: &str) -> String {
    let mut out = String::from("\"");
    for ch in value.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if c.is_control() => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

fn transpile(program: &[Instruction]) -> String {
    let mut output = String::from("// Generated by the Gret compiler. Do not edit this file.\n");
    for instruction in program {
        match instruction {
            Instruction::Output(value) => {
                output.push_str("console.log(");
                output.push_str(&js_string(value));
                output.push_str(");\n");
            }
        }
    }
    output
}

fn execute(program: &[Instruction]) {
    for instruction in program {
        match instruction { Instruction::Output(value) => println!("{}", value) }
    }
}

fn execute_bytecode(bytes: &[u8]) -> Result<(), String> {
    if !bytes.starts_with(MAGIC) { return Err("invalid Gret bytecode header".into()); }
    let mut at = MAGIC.len();
    loop {
        let opcode = *bytes.get(at).ok_or("truncated Gret bytecode")?;
        at += 1;
        match opcode {
            0 => {
                if at != bytes.len() { return Err("trailing data after Gret bytecode end".into()); }
                return Ok(());
            }
            1 => {
                let end_len = at.checked_add(4).ok_or("bytecode length overflow")?;
                let len_bytes: [u8; 4] = bytes.get(at..end_len).ok_or("truncated string length")?
                    .try_into().map_err(|_| "invalid string length")?;
                let len = u32::from_le_bytes(len_bytes) as usize;
                at = end_len;
                let end = at.checked_add(len).ok_or("bytecode length overflow")?;
                let value = std::str::from_utf8(bytes.get(at..end).ok_or("truncated string data")?)
                    .map_err(|_| "invalid UTF-8 in bytecode")?;
                println!("{}", value);
                at = end;
            }
            other => return Err(format!("unknown Gret bytecode opcode: {}", other)),
        }
    }
}

fn require_grt(path: &str) -> Result<(), String> {
    if Path::new(path).extension().and_then(|s| s.to_str()) != Some("grt") {
        return Err("Gret source files must use the .grt extension".into());
    }
    Ok(())
}

fn usage() {
    eprintln!("Gret compiler and interpreter\n\nUsage:\n  gret run <file.grt>\n  gret compile <file.grt> [-o output.grbc]\n  gret exec <file.grbc>\n  gret transpile <file.grt> [-o output.js]");
}

fn run() -> Result<(), String> {
    let args: Vec<String> = env::args().collect();
    if args.len() < 3 { usage(); return Err("missing command or input file".into()); }
    match args[1].as_str() {
        "run" => {
            require_grt(&args[2])?;
            let source = fs::read_to_string(&args[2]).map_err(|e| e.to_string())?;
            let program = parse_source(&source)?;
            execute(&program);
        }
        "compile" => {
            require_grt(&args[2])?;
            let mut output = Path::new(&args[2]).with_extension("grbc").to_string_lossy().into_owned();
            let mut i = 3;
            while i < args.len() {
                if args[i] == "-o" && i + 1 < args.len() {
                    output = args[i + 1].clone(); i += 2;
                } else { return Err(format!("unknown compile argument: {}", args[i])); }
            }
            let source = fs::read_to_string(&args[2]).map_err(|e| e.to_string())?;
            let program = parse_source(&source)?;
            fs::write(&output, encode(&program)?).map_err(|e| e.to_string())?;
            println!("Compiled Gret bytecode: {}", output);
        }
        "exec" => {
            let bytes = fs::read(&args[2]).map_err(|e| e.to_string())?;
            execute_bytecode(&bytes)?;
        }
        "transpile" => {
            require_grt(&args[2])?;
            let mut output = Path::new(&args[2]).with_extension("js").to_string_lossy().into_owned();
            let mut i = 3;
            while i < args.len() {
                if args[i] == "-o" && i + 1 < args.len() {
                    output = args[i + 1].clone(); i += 2;
                } else { return Err(format!("unknown transpile argument: {}", args[i])); }
            }
            let source = fs::read_to_string(&args[2]).map_err(|e| e.to_string())?;
            let program = parse_source(&source)?;
            fs::write(&output, transpile(&program)).map_err(|e| e.to_string())?;
            println!("Transpiled Gret to JavaScript: {}", output);
        }
        _ => { usage(); return Err(format!("unknown command: {}", args[1])); }
    }
    Ok(())
}

fn main() {
    if let Err(error) = run() {
        eprintln!("Gret error: {}", error);
        process::exit(1);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn parses_creator_example() {
        let p = parse_source("void { gret.use(\"hii\") }").unwrap();
        assert_eq!(p, vec![Instruction::Output("hii".into())]);
    }
    #[test]
    fn parses_escaped_strings() {
        let p = parse_source(r#"void { gret.use("a\nb") }"#).unwrap();
        assert_eq!(p, vec![Instruction::Output("a\nb".into())]);
    }
    #[test]
    fn rejects_unapproved_commands() {
        assert!(parse_source(r#"void { print("hii") }"#).is_err());
    }
    #[test]
    fn bytecode_round_trip_format() {
        let p = parse_source(r#"void { gret.use("hii") }"#).unwrap();
        let b = encode(&p).unwrap();
        assert!(b.starts_with(MAGIC));
        assert_eq!(b.last(), Some(&0));
    }
    #[test]
    fn transpiles_to_executable_javascript() {
        let p = parse_source(r#"void { gret.use("hii") }"#).unwrap();
        assert!(transpile(&p).contains("console.log(\"hii\");"));
    }
    #[test]
    fn transpiler_escapes_javascript_strings() {
        let p = parse_source(r#"void { gret.use("a\nb") }"#).unwrap();
        assert!(transpile(&p).contains(r#"console.log("a\nb");"#));
    }
    #[test]
    fn rejects_missing_brace() {
        assert!(parse_source(r#"void { gret.use("hii")"#).is_err());
    }
}
