/*!
 * Bots staff & admin javascript functions
 *
 * Author: Ludovic Watteaux
 */

function view_partner(elem, width='60%', height='80%', args='?_popup') {
    if (!elem.href) {
        var idpartner = get_value(elem);
        elem.href = url_bots_partner + idpartner + '/change/' + args;
    }
    return popup(elem, width, height);
}


function add_partner(elem, width='60%', height='80%', args='&_popup') {
    if (!elem.href) {
        var idpartner = get_value(elem);
        elem.href = url_bots_partner_add + '?idpartner=' + idpartner + '&name=' + idpartner + args;
    }
    return popup(elem, width, height);
}


function view_channel(elem, width='55%', height='80%', args='?_popup') {
    if (!elem.href) {
        var idchannel = get_value(elem);
        elem.href = url_bots_channel + idchannel + '/change/' + args;
    }
    return popup(elem, width, height);
}


function view_route(elem, args='') {
    if (!elem.href) {
        var idroute = get_value(elem);
        elem.href = url_bots_routes + '?idroute=' + idroute + args;
        elem.target = '_blank';
    }
}


function view_translate(elem, args='') {
    if (elem.href) {
        return;
    }
    elem.href = url_bots_translate;
    elem.target = '_blank';
    var td = get_parent_td(elem);
    var tr = td.parentNode;
    if (td.getAttribute('name').substring(0, 3) == 'out') {
        var outeditype = tr.querySelector("[name='outeditype']");
        var outmessagetype = tr.querySelector("[name='outmessagetype']");
        if (outeditype.innerText[0] != '(') {
            elem.href += '?toeditype__exact=' + outeditype.innerText;
        }
        if (td.getAttribute('name') == 'outmessagetype' && outmessagetype.innerText[0] != '(') {
            elem.href += '&tomessagetype=' + outmessagetype.innerText;
        }
        return;
    }
    if (td.getAttribute('name').substring(0, 2) == 'in'|| td.getAttribute('name') == 'divtext') {
        var ineditype = tr.querySelector("[name='ineditype']");
        var inmessagetype = tr.querySelector("[name='inmessagetype']");
    } else {
        var editype = tr.querySelector("[name='editype']");
        var messagetype = tr.querySelector("[name='messagetype']");
    }
    var tscript = tr.querySelector("[name='divtext']");
    // fromeditype (ineditype)
    elem.href += '?fromeditype__exact=' + ineditype.innerText;
    // frommessagetype (inmessagetype)
    if (td != ineditype) {
        elem.href += '&frommessagetype=' + inmessagetype.innerText;
    }
    if (td == tscript && tscript.innerText[0] != '(') {
        elem.href += '&tscript=' + tscript.innerText;
    }
    elem.href += args
}


function get_msgtype(elem) {
    var td = get_parent_td(elem);
    var tr = td.parentNode;
    if (td.getAttribute('name').substring(0, 2) == 'in') {
        var editype = tr.querySelector("[name='ineditype']");
        var messagetype = tr.querySelector("[name='inmessagetype']");
    } else if (td.getAttribute('name').substring(0, 3) == 'out') {
        var editype = tr.querySelector("[name='outeditype']");
        var messagetype = tr.querySelector("[name='outmessagetype']");
    } else {
        var editype = tr.querySelector("[name='editype']");
        var messagetype = tr.querySelector("[name='messagetype']");
    }
    if (editype && messagetype) {
        return [editype.innerText, messagetype.innerText];
    }
}


function view_grammarsrc(elem) {
    /* Used by botstable/dropdown/messagetype */
    if (elem.href) {
        return view_src(elem);
    }
    var msgtype = get_msgtype(elem);
    if (msgtype) {
        elem.title = elem.getAttribute('data-after');
        return view_src(elem, 'grammars', msgtype[0], msgtype[1]);
    }
    var err = 'Message type not found !';
    elem.title = err;
    alert(err);
    console.error(err);
}


function view_src(elem) {
    /* Set href of input link element with bots source filer url and arguments:
     * args[0]: link element
     * args[1]: ('grammars', 'mappings', ...)
     * args[2]: editype: ('xml', 'x12', 'edifact', ...)
     * args[3]: messagetype: ('ORDERD96A', '850005010', 'UBL21.Invoice', ...)
     */
    if (!elem.href) {
        var args = Array.prototype.slice.call(arguments, 1);
        if (args.length < 2) {
            var err = 'Not enought arguments to format href.';
            alert(err);
            console.error(err);
            return false;
        }
        args[args.length -1] = args[args.length -1].replaceAll('.', '/') + '.py';
        elem.title += ': ' + args.join('/');
        elem.href = url_bots_srcfiler + '/?src=' + args.join('/');
        elem.target = elem.href;
    }
    if (event.type == 'click') {
        if (!window.menubar.visible && elem.getAttribute('onclick').indexOf('popup(') == -1) {
            return popup(elem);
        }
    }
    return elem.href;
}
