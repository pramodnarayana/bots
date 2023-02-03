/* Bots filer javascript functions
*
* Author: Ludovic Watteaux
*/
var ta_contents = [];

function fill_ta_content(num) {
    var ta_content = document.querySelector('#ta_content' + num);
    ta_contents[num].replaceAll('\r\n', '\n').split('\n').forEach((line) => {
        var span = document.createElement('span');
        span.innerText = line;
        ta_content.appendChild(span);
    });
}

function numbered(cbx, num) {
    var href = document.location.href.replace('&numbered=0', '').replace('&numbered=1', '');
    if (document.location.href.indexOf('&numbered=') == -1) {
        href += '&numbered=';
        if (cbx.checked) {
            href += '1';
        } else {
            href += '0';
        }
    }
    document.location.href = href;
}
