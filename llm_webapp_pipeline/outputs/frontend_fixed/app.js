var textInput = document.getElementById('noteInput');
var addNoteBtn = document.getElementById('addNoteBtn');
var myDialog = document.getElementById('myDialog');
var listItems = document.querySelectorAll('[data-role="listItem"]');

addNoteBtn && addNoteBtn.addEventListener('click', function() { /* TODO */ });
myDialog && (myDialog.showModal = function() { /* TODO */ });

for(var i = 0; i < listItems.length; i++) {
    var item = listItems[i];
    
    if(!item || !item.dataset || !item.dataset.role) continue;
    
    switch(item.dataset.role) {
        case 'editButton':
            item.addEventListener('click', function() { /* TODO */ });
            break;
        case 'deleteButton':
            item.addEventListener('click', function() { /* TODO */ });
            break;
        default:
    }
}

function renderList() { /* TODO */ }
function exportAsBlob() { /* TODO */ }

var listContainer = document.getElementById('listContainer');
if(listContainer) {
    listContainer.addEventListener('click', function(e) {
        var role = e.target.dataset && e.target.dataset.role;
        
        switch(role) {
            case 'editButton':
                break;
            case 'deleteButton':
                break;
            default:
        }
    });
}