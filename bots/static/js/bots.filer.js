/* Bots filer javascript functions
*
* Author: Ludovic Watteaux
*/
var ta_contents = [];

function fill_ta_content(num, numbered=true) {
    var ta_content = document.querySelector('#ta_content' + num);
    ta_content.innerText = '';
    if (numbered) {
        ta_content.classList.add('numbered');
        ta_contents[num].replaceAll('\r\n', '\n').split('\n').forEach((line) => {
            var span = document.createElement('span');
            span.innerText = line;
            ta_content.appendChild(span);
        });
    } else {
        ta_content.classList.remove('numbered');
        ta_content.innerText = ta_contents[num];
    }
}
