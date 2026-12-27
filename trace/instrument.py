"""Add source locations to a private copy of the Blood watch compiler."""


def instrument(src, paths):
    def change(unit, old, new, count=1):
        file = src / (unit + '.blood')
        text = file.read_text()
        if text.count(old) != count:
            raise ValueError(f'Unexpected compiler source in {unit} at {old!r}')
        file.write_text(text.replace(old, new))

    # Each line number carries a file index in the upper 32 bits. The parser
    # already propagates this value from the token into the corresponding node.
    tags = ''.join(f'    if path.ends_with("/{name}") {{p.line={(i << 32) + 1}}}\n'
                   for i, name in enumerate(paths, 1))
    change('parse', '    if !p_lex(text,mut p) {\n', tags + '    if !p_lex(text,mut p) {\n')

    for unit, names in [('lower', ['LCtx']), ('ops', ['Op', 'Func']), ('emit', ['Ins', 'Body'])]:
        for name in names:
            key = 'struct ' + name + ' {'
            change(unit, key, key + '\n    origin:u64=0,')

    # Save and restore the active expression around recursive lowering.
    change('lower', 'let c=LCtx {f:Func {name:name.clone()',
           'let c=LCtx {origin:n.line,f:Func {origin:n.line,name:name.clone()')
    change('lower', 'c.f.code.push(Op {kind:', 'c.f.code.push(Op {origin:c.origin,kind:', 2)
    for decl, args in [
        ('l_expr(t:Tree,mut c:LCtx,id:u64,want:u32) -> LVal', 't,mut c,id,want'),
        ('l_place(t:Tree,mut c:LCtx,id:u64) -> LPlace', 't,mut c,id'),
        ('l_branch(t:Tree,mut c:LCtx,id:u64,on:bool,dest:u32)', 't,mut c,id,on,dest'),
    ]:
        returns = ' -> ' in decl
        start, end = ('let v=', '    v\n') if returns else ('', '')
        key = 'fn ' + decl + ' {'
        change('lower', key, key + '\n    let before=c.origin\n'
               '    if id!=0 {c.origin=t.nodes[id].line}\n'
               f'    {start}tracked_{decl.split("(")[0]}({args})\n'
               '    c.origin=before\n' + end + '}\nfn tracked_' + decl + ' {')

    for unit in ('emit', 'select'):
        change(unit, 'b.ins.push(Ins {kind:', 'b.ins.push(Ins {origin:b.origin,kind:', 2)
    change('select', '    emit(mut b,"entry"', '    b.origin=f.origin\n    emit(mut b,"entry"')
    change('select', 'let k=o.kind', 'let k=o.kind\n        b.origin=o.origin')

    # Report the final operands after layout splits a long branch. Keep both
    # firmware outputs unchanged. Trace records go to the host standard error.
    change('layout', 'append_op(mut code:std.bytes.Bytes,k:', 'append_op(mut code:std.bytes.Bytes,origin:u64,k:')
    change('layout', 'append_op(mut code,', 'append_op(mut code,i.origin,', 3)
    change('layout', '    let word=encode(k,', '    std.sys.Stdio.eprintln("@ $pc $origin $k $d $x $y $imm")\n    let word=encode(k,')
