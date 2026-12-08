import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';

const web = fileURLToPath(new URL('../web', import.meta.url));
const req = createRequire(web+'/package.json');
const {createServer}=await import(web+'/node_modules/vite/dist/node/index.js');
const React=req('react');
const {renderToStaticMarkup}=req('react-dom/server');
const vite=await createServer({root:web,server:{middlewareMode:true,hmr:false},appType:'custom'});
try {
 const {LeaveCategorySuggestions}=await vite.ssrLoadModule('/src/LeaveCategorySuggestions.tsx');
 const {suggestedLeaveCategories,availableLeaveCategories}=await vite.ssrLoadModule('/src/leaveCategories.ts');
 const all = suggestedLeaveCategories.flatMap(x=>x.names);
 const render=configured=>renderToStaticMarkup(React.createElement(LeaveCategorySuggestions,{configured,onAdd(){}}));
 assert.equal(all.length,16);
 const html=render([' annual leave ','SICK LEAVE']);
 assert.ok(html.includes('<optgroup label="Family and care">'));
 assert.ok(html.includes('value="Bereavement Leave"'));
 assert.ok(!html.includes('value="Annual Leave"')&&!html.includes('value="Sick Leave"'));
 assert.ok(html.includes('disabled=""')&&html.includes('Configure selected category'));
 assert.deepEqual(availableLeaveCategories(all),[]);
 assert.equal(render(all),'');
 console.log('PASS 16 standard suggestions, rendered group labels and hidden duplicates');
} finally {await vite.close()}
