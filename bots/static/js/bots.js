/*!
* Bots ui javascript functions
*
* Author: Ludovic Watteaux
*/

function _popup(href, width='80%', height='80%', target='') {
    if (typeof(width) == 'string' && width.indexOf('%') > -1) {
        width = window.screen.width * Number(width.split('%')[0]) * 0.01;
    }
    if (typeof(height) == 'string' && height.indexOf('%') > -1) {
        height = window.screen.height * Number(height.split('%')[0]) * 0.01;
    }
    window.open(href, target||href, 'width=' + width + ', height=' + height);
}


function popup(a, width='80%', height='80%', args='') {
    if (a.href) {
        _popup(a.href + args, width, height, a.name||a.target);
    }
    return false;
}


function add_shortcut(elem) {
    var pathargs = window.location.href.split(window.location.pathname)[1]
    var shortcut_url = window.location.pathname + pathargs;
    var paths = shortcut_url.split('/');
    if (paths[paths.length - 1]) {
        var shortcut_name = paths[paths.length - 1];
        if (shortcut_name[0] == '?') {
            shortcut_name = paths[paths.length - 2] + shortcut_name;
        }
    } else {
        var shortcut_name = paths[paths.length - 2];
    }
    shortcut_name = shortcut_name.replace('?', ' ').replace('&', ' ');
    var shortcut_name = prompt('Shortcut url: ' + shortcut_url + '\nName:', shortcut_name);
    if (!shortcut_name) {
        return false;
    }
    elem.href += '?ccodeid=shortcut';
    elem.href += '&rightcode=' + encodeURIComponent(shortcut_url);
    elem.href += '&leftcode=' + encodeURIComponent(shortcut_name);
    if (elem.getAttribute('attr8')) {
        elem.href += '&attr8=' + encodeURIComponent(elem.getAttribute('attr8'));
    }
    elem.href += '&attr2=custom';
}
