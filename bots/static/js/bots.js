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
        botsheader = th_sorted.getElementsByClassName("botsheader");
        if (document.getElementById('id_sortedasc').value === 'True') {
            sort_tag = "▲";
        } else {
            sort_tag = "▼";
        };
        botsheader[0].innerHTML = sort_tag + botsheader[0].innerHTML;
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
