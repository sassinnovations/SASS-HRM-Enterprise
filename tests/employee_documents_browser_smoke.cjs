// Run against a disposable local stack only. Create the two synthetic accounts below.
// Set SASS_EMPLOYEE_DOCUMENTS_TEST_PASSWORD to their shared disposable password.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const base = process.env.SASS_EMPLOYEE_DOCUMENTS_TEST_BASE || 'http://127.0.0.1:5173';
const withFile = process.env.SASS_DOCUMENTS_TEST_ATTACH === '1'; // Needs a key and test scanner.
const testFile = Buffer.from('Synthetic employee document fixture\n');
const password = process.env.SASS_EMPLOYEE_DOCUMENTS_TEST_PASSWORD;
if (process.env.SASS_HRM_TESTING !== '1' || process.env.DB_ENGINE !== 'sqlite' || !password)
  throw Error('Use disposable SQLite accounts and set the synthetic test password.');
if (!['127.0.0.1','localhost'].includes(new URL(base).hostname)) throw Error('Use a local disposable server.');
(async () => {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined});
  const original = 'Synthetic document ' + Date.now();
  async function login(email) {
    const page = await browser.newPage();
    await page.goto(base + '/sign-in');
    await page.locator('#sass-login-email').fill(email);
    await page.locator('#sass-login-password').fill(password);
    await page.getByRole('button',{name:'Sign in to SASS HRM'}).click();
    await page.waitForFunction(() => Boolean(sessionStorage.getItem('sass_token')));
    await page.goto(base + '/services/employee-documents');
    await page.getByRole('heading',{name:'Employee documents',exact:true}).waitFor();
    return page;
  }
  try {
    const admin = await login('documents-admin@test.invalid');
    await admin.getByRole('button',{name:'Register document',exact:true}).click();
    const modal = admin.getByRole('dialog');
    const ownerOption = modal.getByLabel('Employee').getByRole('option',{name:/^Synthetic Document Owner(?: \(.*\))?$/});
    await modal.getByLabel('Employee').selectOption(await ownerOption.getAttribute('value'));
    await modal.getByLabel('Document title').fill(original);
    if (withFile) {
      await modal.getByLabel(/Document file/).setInputFiles({name:'synthetic-doc.txt',mimeType:'text/plain',buffer:testFile});
      await modal.getByRole('button',{name:'Remove file',exact:true}).waitFor();
    }
    await modal.getByRole('button',{name:'Register document',exact:true}).click();
    const row = admin.getByRole('row').filter({hasText:original});
    await row.getByRole('button',{name:'Edit',exact:true}).click();
    assert.equal(await modal.getByLabel('Document title').inputValue(),original);
    await modal.getByLabel('Document title').fill(original + ' revised');
    await modal.getByLabel('Document type').selectOption('Certificate');
    await modal.getByRole('button',{name:'Save changes',exact:true}).click();
    await row.getByText(original + ' revised',{exact:true}).waitFor();
    await row.getByText('Certificate',{exact:true}).waitFor();
    const employee = await login('documents-owner@test.invalid');
    const theirRow = employee.getByRole('row').filter({hasText:original});
    await theirRow.waitFor();
    assert.equal(await theirRow.getByRole('button',{name:/^(Edit|Delete)$/}).count(),0);
    if (withFile) {
      const receiving = employee.waitForEvent('download');
      await theirRow.getByRole('button',{name:'Download synthetic-doc.txt',exact:true}).click();
      const downloaded = await receiving;
      assert.equal(downloaded.suggestedFilename(),'synthetic-doc.txt');
      assert.deepEqual(await fs.readFile(await downloaded.path()),testFile);
    } else {
      await theirRow.getByText('No file',{exact:true}).waitFor();
    }
    await row.getByRole('button',{name:'Delete',exact:true}).click();
    await modal.getByRole('button',{name:'Cancel',exact:true}).click();
    await row.waitFor();
    await row.getByRole('button',{name:'Delete',exact:true}).click();
    await modal.getByRole('button',{name:'Delete document',exact:true}).click();
    await row.waitFor({state:'hidden'});
    await employee.reload();
    await employee.getByRole('heading',{name:'Employee documents',exact:true}).waitFor();
    await theirRow.waitFor({state:'hidden'});
    console.log('PASS Employee documents register, edit, owner visibility, cancel and confirmed delete');
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
