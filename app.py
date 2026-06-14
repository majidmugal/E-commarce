from flask import Flask, render_template,redirect, url_for , flash,request
from flask import session
from werkzeug.security import generate_password_hash, check_password_hash
import os
from werkzeug.utils import secure_filename

from models import db, User ,Product ,Order
from forms import RegisterForm, LoginForm , ProductForm
from flask_login import LoginManager, logout_user , login_user, login_required, current_user

app = Flask(__name__)

app.config["SECRET_KEY"] = "mysecretkey"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///ecommerce.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))



@app.route("/")
def home():
    return render_template("home.html")



@app.route("/register", methods=["GET", "POST"])
def register():

    form = RegisterForm()

    if form.validate_on_submit():

        existing_email = User.query.filter_by(
            email=form.email.data
        ).first()

        if existing_email:
            flash("Email already exists", "danger")
            return render_template(
                "register.html",
                form=form
            )

        existing_username = User.query.filter_by(
            username=form.username.data
        ).first()

        if existing_username:
            flash("Username already exists", "danger")
            return render_template(
                "register.html",
                form=form
            )

        hashed_password = generate_password_hash(
            form.password.data
        )

        user = User(
            username=form.username.data,
            email=form.email.data,
            password=hashed_password
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration Successful", "success")

        return render_template(
            "register.html",
            form=RegisterForm()
        )

    return render_template(
        "register.html",
        form=form
    )


@app.route("/login", methods=["GET", "POST"])
def login():

    form = LoginForm()

    if form.validate_on_submit():

        user = User.query.filter_by(
            email=form.email.data
        ).first()

        if user and check_password_hash(user.password, form.password.data):

            login_user(user)

            flash("Login Successful", "success")

            return redirect("/dashboard")

        flash("Invalid Email or Password", "danger")

    return render_template("login.html", form=form)
    


@app.route("/dashboard")
@login_required
def dashboard():

    return render_template("dashboard.html")


@app.route("/logout")
@login_required
def logout():

    logout_user()

    flash("Logged Out Successfully", "success")

    return redirect(url_for("home"))



@app.route("/add-product", methods=["GET", "POST"])
@login_required
def add_product():

    form = ProductForm()

    if form.validate_on_submit():

        image_file = form.image.data

        filename = None

        if image_file:

            filename = secure_filename(image_file.filename)

            image_file.save(
                os.path.join(
                    app.root_path,
                    "static/uploads",
                    filename
                )
            )

        product = Product(
            name=form.name.data,
            price=float(form.price.data),
            description=form.description.data,
            image=filename,
            rating=float(form.rating.data),
            stock=int(form.stock.data)
        )

        db.session.add(product)
        db.session.commit()

        flash("Product Added Successfully", "success")

        return redirect(url_for("products"))

    return render_template(
        "add_product.html",
        form=form
    )




@app.route("/edit-product/<int:id>", methods=["GET", "POST"])
@login_required
def edit_product(id):

    product = Product.query.get_or_404(id)

    form = ProductForm(
        obj=product
    )

    if form.validate_on_submit():

        product.name = form.name.data
        product.price = form.price.data
        product.description = form.description.data

        db.session.commit()

        flash("Product Updated Successfully", "success")

        return redirect("/products")

    return render_template(
        "edit_product.html",
        form=form,
        product=product
    )


@app.route("/products")
def products():

    search = request.args.get("search")

    if search:
        products = Product.query.filter(
            Product.name.ilike(f"%{search}%")
        ).all()
    else:
        products = Product.query.all()

    return render_template(
        "products.html",
        products=products,
        search=search
    )

@app.route("/add-to-cart/<int:id>")
def add_to_cart(id):

    cart = session.get("cart", {})

    cart[str(id)] = cart.get(str(id), 0) + 1

    session["cart"] = cart

    flash("Product added to cart", "success")

    return redirect("/products")


@app.route("/remove-from-cart/<int:id>")
def remove_from_cart(id):

    cart = session.get("cart", {})

    if str(id) in cart:
        cart.pop(str(id))

    session["cart"] = cart

    flash("Removed from cart", "success")

    return redirect("/cart")



@app.route("/delete-product/<int:id>")
def delete_product(id):

    product = Product.query.get_or_404(id)

    if product.orders:
        flash("Cannot delete product. Orders exist.", "danger")
        return redirect("/products")

    db.session.delete(product)
    db.session.commit()

    return redirect("/products")



@app.route("/cart")
def cart():

    cart = session.get("cart", {})

    print(cart)

    items = []
    total = 0

    for id, qty in cart.items():

        product = Product.query.get(int(id))

        if not product :
            continue

        subtotal = product.price * qty

        items.append({
            "id": product.id,
            "name": product.name,
            "qty": qty,
            "subtotal": subtotal,
            "price":product.price,
            "image": product.image
            
        })

        total += subtotal

    return render_template("cart.html", products=items, total=total)



@app.route("/checkout")
@login_required
def checkout():

    cart = session.get("cart", {})

    for id, qty in cart.items():

        product = Product.query.get(int(id))

        if not product :
            continue

        order = Order(
            user_id=current_user.id,
            product_id=product.id,
            quantity=qty,
            total_price=product.price * qty
        )

        db.session.add(order)

    db.session.commit()

    session.pop("cart", None)

    flash("Order placed successfully!", "success")

    return render_template("checkout.html")


@app.route("/my-orders")
@login_required
def my_orders():

    orders = Order.query.filter_by(user_id=current_user.id).all()
    return render_template( "orders.html",orders=orders)

@app.route("/product/<int:id>")
def product_detail(id):

    product = Product.query.get_or_404(id)

    return render_template("product_detail.html", product=product)


with app.app_context():
    db.create_all()

if __name__ == "__main__":

    app.run(debug=True)


