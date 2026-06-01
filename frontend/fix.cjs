const fs = require('fs');
const files = ['src/pages/AIAssistant.tsx', 'src/pages/Analytics.tsx', 'src/pages/Dashboard.tsx', 'src/pages/Subjects.tsx', 'src/pages/Tasks.tsx'];
for (const file of files) {
  let content = fs.readFileSync(file, 'utf8');
  content = content.replace(/\\\`/g, '\`').replace(/\\\$/g, '$');
  fs.writeFileSync(file, content);
}
console.log('Fixed escaping in files');
