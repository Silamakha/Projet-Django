// Cacher automatiquement les messages
setTimeout(function() {
  document.querySelectorAll('.alert').forEach(function(alert) {
    new bootstrap.Alert(alert).close();
  });
}, 5000);

// Tooltips
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => {
    new bootstrap.Tooltip(el);
  });
});

// Mettre à jour le badge du panier
function updateBadgePanier() {
  fetch("/commandes/count")
    .then(response => response.json()) 
    .then(data => {
      const badge = document.getElementById('badge-panier');
      if (data && data.count > 0) {
        badge.textContent = data.count;
        badge.classList.remove('d-none');
      } else {
        badge.classList.add('d-none');
      }
    });
}

document.addEventListener('DOMContentLoaded', () => {
  updateBadgePanier();

  // Ouverture modal panier
  const panierModal = document.getElementById('panierModal');
  if (panierModal) {
    panierModal.addEventListener('show.bs.modal', function () {
      fetch("commandes/panier/contenu/")
        .then(response => response.text()) 
        .then(html => {
          document.querySelector("#panierModal .modal-body").innerHTML = html;
        });
    });
  }
});

// Modifier la quantité dans le panier
function modifierQuantite(menuId, action) {
  fetch(`/commandes/modifier/${menuId}/${action}/`)
    .then(res => res.json()) 
    .then(data => {
      if (data.quantite === 0) {
        document.getElementById(`ligne-${menuId}`).remove();
      } else {
        document.getElementById(`quantite-${menuId}`).textContent = data.quantite;
        document.getElementById(`sous-total-${menuId}`).textContent = data.sous_total.toFixed(2) + ' FCFA';
      }
      document.getElementById('total-panier').textContent = data.total.toFixed(2) + ' FCFA';
      updateBadgePanier();
    });
}

// Supprimer du panier
function supprimerMenu(menuId) {
  fetch(`/commandes/supprimer/${menuId}/`)
    .then(res => res.json()) 
    .then(data => {
      if (data.success) {
        document.getElementById(`ligne-${menuId}`).remove();
        document.getElementById('total-panier').textContent = data.total.toFixed(2) + ' FCFA';
        updateBadgePanier();
      }
    });
}


  // Changer la quantité temporaire dans le modal des menus
  const quantites = {};

  function changerQuantite(menuId, action) {
    if (!(menuId in quantites)) {
      quantites[menuId] = 1;
    }
    if (action === 'plus') {
      quantites[menuId]++;
    } else if (action === 'moins' && quantites[menuId] > 1) {
      quantites[menuId]--;
    }
    document.getElementById(`quantite-${menuId}`).textContent = quantites[menuId];
  }
  
  // Ajouter avec la quantité
  function ajouterAvecQuantite(menuId) {
    const quantite = quantites[menuId] || 1;

    fetch(`/commandes/ajouter/${menuId}/?qte=${quantite}`) 
      .then(response => {
        if (response.ok) {
          updateBadgePanier();

          // Fermer le modal
          const modal = bootstrap.Modal.getInstance(document.getElementById(`menuModal${menuId}`)); 
          if (modal) modal.hide();

          // Pas besoin de recharger le panier, le modal sera chargé à l'ouverture
        }
      });
  }


//   // Loading more menus
//   document.addEventListener('DOMContentLoaded', function () {
//     const btn = document.getElementById('loadMoreBtn'); 
//     const hiddenItems = document.querySelectorAll('.menu-item.d-none'); 
//     if (btn) {
//       btn.addEventListener('click', () => {
//         hiddenItems.forEach(item => item.classList.remove('d-none')); 
//         btn.style.display = 'none';
//       });
//     }
//   });

// document.addEventListener('DOMContentLoaded', () => {
//   const loadBtn = document.getElementById('loadMoreBtn');
//   if (loadBtn) {
//     loadBtn.addEventListener('click', () => {
//       document.querySelectorAll('.menu-item.d-none').forEach(el => el.classList.remove('d-none'))
//       loadBtn.style.display = 'none'
//     })
//   }
// });

  // Hover menus
  document.querySelectorAll('.menu-card').forEach(card => {
    card.addEventListener('mouseenter', () => {
      card.classList.add('shadow-lg'); 
      card.style.transform = 'translateY(-4px)';
    });
    card.addEventListener('mouseleave', () => {
      card.classList.remove('shadow-lg'); 
      card.style.transform = 'translateY(0)';
    });
  });


function filterCategory(id) {
  const url = id === 0 ? "/menus/par_categorie/0/" : `/menus/par_categorie/${id}/`;
  fetch(url)
    .then(response => response.text()) 
    .then(html => {
      const menuList = document.getElementById('menu-list');
      menuList.innerHTML = html;

      // appliquer la classe .fade-up sur chaque élément chargé
      menuList.querySelectorAll('.menu-item').forEach(item => {
        item.classList.add('fade-up');
      });

      // (Optionnel) tu peux lancer d’autres initializations, hover, etc.
    })
    .catch(err => console.error(err));  
}


  document.addEventListener('DOMContentLoaded', function () {
    const btn = document.getElementById('loadMoreBtn');
    const hiddenRows = document.querySelectorAll('.commande-item.d-none');
    if (btn) {
      btn.addEventListener('click', () => {
        hiddenRows.forEach(row => row.classList.remove('d-none'));
        btn.style.display = 'none';
      });
    }
  });
  