const likeHeartArray = document.querySelectorAll('.like-icon');
const likeButtonArray = document.querySelectorAll('.card__like-button');
const iconButtonArray = document.querySelectorAll('.card__icon-button');

likeHeartArray.forEach((heart, index) => {
  const button = likeButtonArray[index];
  const iconButton = iconButtonArray[index];
  let textTimer;
  function toggleIsLiked() {
    const liked = heart.classList.toggle('is-liked');
    button.setAttribute('aria-pressed', String(liked));
    iconButton.setAttribute('aria-pressed', String(liked));
    clearTimeout(textTimer);
    textTimer = setTimeout(() => {
      button.querySelector('.button__text').textContent = liked ? 'Unlike' : 'Like';
    }, 500);
  }
  iconButton.addEventListener('click', toggleIsLiked);
  button.addEventListener('click', toggleIsLiked);
});
