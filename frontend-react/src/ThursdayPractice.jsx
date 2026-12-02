
const clothingItems = [
  {
    id: 1,
    name: "Classic T-Shirt",
    price: 850,
  },
  {
    id: 2,
    name: "Denim Jacket",
    price: 2500,
  },
  {
    id: 3,
    name: "Classic Hoodie",
    price: 2200,
  },
];

function ClothingItem({ item }) {
  return (
    <div>
      <h3>{item.name}</h3>
      <p>Price: KSh {item.price}</p>
    </div>
  );
}

function ThursdayPractice() {
  return (
    <div>
      <h1>PURE STYLE</h1>
      <h2>Our Clothing Collection</h2>

      {clothingItems.map((item) => (
        <ClothingItem key={item.id} item={item} />
      ))}
    </div>
  );
}

export default ThursdayPractice;
