/*!
 * Bots ui javascript functions
 */

function add_class_sortedby() {
    sortedby = document.getElementById('id_sortedby').value;
    //console.debug('sortedby: ' + sortedby);
    if (sortedby) {
        th_sorted = document.getElementById('th_' + sortedby);
        if (!th_sorted) {
            return false;
        }
        th_sorted.classList.add("sortedby");
        if (document.getElementById('id_sortedasc').value === 'True') {
            // sort_tag = "▲";
	    var cssclass = 'sortedasc';
        } else {
            // sort_tag = "▼";
	    var cssclass = 'sorted';
        };
        var div = document.createElement('div');
        div.innerHTML = '<button class="botsheader ico-del-ha ' + cssclass + '" type="submit" name="order" value="" title="Clear sorting"></button>';
        var botsheader = th_sorted.getElementsByClassName("botsheader");
        botsheader[0].parentElement.insertBefore(div.firstChild, botsheader[0]);
    };
};


function popup(elm, width=1200, height=600, args='') {
    window.open(elm.href + args, elm.name||elm.href, 'width=' + width + ', height=' + height);
    return false;
}


function checkall(checkbox, name) {
    checkboxes = document.getElementsByName(name);
    for (var i=0, n=checkboxes.length; i<n; i++) {
        checkboxes[i].checked = checkbox.checked;
    }
}

function filterfield(elem, id, prefix='') {
    while (!elem.classList.contains('dropdown')) {
        elem = elem.parentNode;
    }
    // alert('Dropdown content: ' + elem.innerText);
    var filter = document.getElementById(id);
    if (filter.options) {
        filter.value = prefix + elem.innerText;
    } else {
        filter.value += ' ' + prefix + elem.innerText;
    }
}
