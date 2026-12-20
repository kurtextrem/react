"""Run from a clean React checkout of either revision with dependencies installed."""
from pathlib import Path
import subprocess
host=Path('packages/react-reconciler/src/ReactFiberCommitHostEffects.js')
test=Path('packages/react-dom/src/__tests__/ReactDOMFiber-test.js')
h,t=host.read_text(),test.read_text()
assert h.count('node.sibling.return = node.return;')==1
try:
 host.write_text(h.replace('node.sibling.return = node.return;', 'global.steps++; node.sibling.return = node.return;'))
 i=t.index("  it('should render strings")
 test.write_text(t[:i]+"""
  it('counts placement steps', async () => {
    for (const n of [4, 64, 1000]) {
      const rows = Array.from({length: n}, (_, i) => <li key={i}>{i}</li>);
      const end = <li key="end">End</li>;
      await act(() => root.render(<ul>{[end]}</ul>));
      global.steps = 0;
      const insert = jest.spyOn(container.firstChild, "insertBefore");
      await act(() => root.render(<ul>{[...rows, end]}</ul>));
      expect(insert.mock.calls.length).toBe(n);
      insert.mock.calls.forEach(([node, anchor], i) => {
        expect(node.textContent).toBe(String(i));
        expect(anchor).toBe(container.firstChild.lastChild);
      });
      insert.mockRestore();
      expect(container.firstChild.childNodes.length).toBe(n + 1);
      expect(container.firstChild.lastChild.textContent).toBe('End');
      process.stdout.write('rows=' + n + ' steps=' + global.steps + '\\n');
    }
  });
""" + t[i:])
 subprocess.run(['yarn','test','--prod','ReactDOMFiber-test','--runInBand','-t','counts placement steps'],check=True)
finally:
 host.write_text(h)
 test.write_text(t)
